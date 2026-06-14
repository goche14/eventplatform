from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.db.models import Count, Avg, Q
from django.conf import settings

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly, AllowAny
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view

from .filters import EventFilter
from .models import Event, Registration, Review, Category, Tag
from .permissions import IsOrganizer, IsOwnerOrReadOnly, IsConfirmedAttendee
from .serializers import (
    CategorySerializer, TagSerializer,
    EventListSerializer, EventDetailSerializer,
    RegistrationSerializer, RegistrationStatusSerializer,
    ReviewSerializer, EventMediaSerializer, EventStatsSerializer,
)
from .services import EventService, RegistrationService, ReviewService, EventMediaService
from .throttles import RegistrationBurstThrottle

CACHE_TTL = getattr(settings, "CACHE_TTL", 300)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [AllowAny]


class EventViewSet(viewsets.ModelViewSet):
    queryset = (
        Event.objects
        .select_related("organizer", "category")
        .prefetch_related("tags", "media")
    )
    filterset_class = EventFilter
    search_fields = ["title", "description"]
    ordering_fields = ["start_date", "created_at"]
    ordering = ["-created_at"]
    http_method_names = ["get", "post", "patch", "delete"]

    def get_serializer_class(self):
        if self.action == "list":
            return EventListSerializer
        return EventDetailSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), IsOrganizer()]
        if self.action in ("partial_update", "destroy"):
            return [IsAuthenticated(), IsOwnerOrReadOnly()]
        return [IsAuthenticatedOrReadOnly()]

    def get_queryset(self):
        return super().get_queryset().annotate(
            registration_count_annotated=Count(
                "registrations",
                filter=Q(registrations__status="confirmed"),
            )
        )

    def list(self, request, *args, **kwargs):
        cache_key = f"event_list_{request.query_params.urlencode()}"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached)
        response = super().list(request, *args, **kwargs)
        cache.set(cache_key, response.data, CACHE_TTL)
        return response

    def perform_create(self, serializer):
        validated_data = dict(serializer.validated_data)
        event = EventService.create_event(self.request.user, validated_data)
        serializer.instance = event

    def perform_update(self, serializer):
        EventService.update_event(serializer.instance, dict(serializer.validated_data))

    @extend_schema(summary="Global event statistics", responses={200: EventStatsSerializer})
    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        cached = cache.get("event_stats")
        if cached:
            return Response(cached)

        total = Event.objects.count()
        published = Event.objects.filter(status="published").count()
        total_regs = Registration.objects.count()
        by_status = {
            item["status"]: item["count"]
            for item in Event.objects.values("status").annotate(count=Count("id"))
        }
        top_events = [
            {
                "id": e["id"],
                "title": e["title"],
                "registration_count": e["reg_count"],
                "avg_rating": round(e["avg_rating"] or 0, 2),
            }
            for e in Event.objects.annotate(
                reg_count=Count("registrations", filter=Q(registrations__status="confirmed")),
                avg_rating=Avg("reviews__rating"),
            ).order_by("-reg_count")[:5].values("id", "title", "reg_count", "avg_rating")
        ]

        data = {
            "total_events": total,
            "published_events": published,
            "total_registrations": total_regs,
            "events_by_status": by_status,
            "top_events": top_events,
        }
        cache.set("event_stats", data, CACHE_TTL)
        return Response(data)


class RegistrationViewSet(viewsets.ModelViewSet):
    http_method_names = ["get", "post", "patch", "delete"]

    def get_throttles(self):
        if self.action == "create":
            return [RegistrationBurstThrottle()]
        return super().get_throttles()

    def get_permissions(self):
        return [IsAuthenticated()]

    def get_queryset(self):
        return (
            Registration.objects
            .filter(event_id=self.kwargs.get("event_pk"))
            .select_related("user", "event")
        )

    def get_serializer_class(self):
        if self.action == "partial_update":
            return RegistrationStatusSerializer
        return RegistrationSerializer

    def create(self, request, *args, **kwargs):
        try:
            event = Event.objects.get(pk=self.kwargs.get("event_pk"))
        except Event.DoesNotExist:
            return Response({"detail": "Event not found."}, status=status.HTTP_404_NOT_FOUND)
        try:
            registration = RegistrationService.register_user(request.user, event)
        except ValidationError as exc:
            return Response({"detail": exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            RegistrationSerializer(registration, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )

    def partial_update(self, request, *args, **kwargs):
        registration = self.get_object()
        if registration.event.organizer != request.user:
            return Response(
                {"detail": "Only the event organizer can update registration status."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = RegistrationStatusSerializer(registration, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = RegistrationService.update_status(registration, serializer.validated_data["status"])
        return Response(RegistrationSerializer(updated, context={"request": request}).data)

    def destroy(self, request, *args, **kwargs):
        registration = self.get_object()
        if registration.user != request.user and registration.event.organizer != request.user:
            return Response(
                {"detail": "You cannot cancel this registration."},
                status=status.HTTP_403_FORBIDDEN,
            )
        RegistrationService.cancel_registration(registration)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    http_method_names = ["get", "post", "patch", "delete"]

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), IsConfirmedAttendee()]
        if self.action in ("partial_update", "destroy"):
            return [IsAuthenticated(), IsOwnerOrReadOnly()]
        return [IsAuthenticatedOrReadOnly()]

    def get_queryset(self):
        return Review.objects.filter(event_id=self.kwargs.get("event_pk")).select_related("user", "event")

    def create(self, request, *args, **kwargs):
        try:
            event = Event.objects.get(pk=self.kwargs.get("event_pk"))
        except Event.DoesNotExist:
            return Response({"detail": "Event not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            review = ReviewService.create_review(request.user, event, serializer.validated_data)
        except ValidationError as exc:
            return Response({"detail": exc.message}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ReviewSerializer(review, context={"request": request}).data, status=status.HTTP_201_CREATED)

    def perform_update(self, serializer):
        ReviewService.update_review(serializer.instance, serializer.validated_data)


class EventMediaViewSet(viewsets.GenericViewSet):
    serializer_class = EventMediaSerializer
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [IsAuthenticated, IsOrganizer]

    def create(self, request, *args, **kwargs):
        try:
            event = Event.objects.get(pk=self.kwargs.get("event_pk"), organizer=request.user)
        except Event.DoesNotExist:
            return Response({"detail": "Event not found or you are not the organizer."}, status=status.HTTP_404_NOT_FOUND)
        file = request.FILES.get("file")
        if not file:
            return Response({"detail": "No file provided."}, status=status.HTTP_400_BAD_REQUEST)
        media = EventMediaService.upload_media(event, file)
        return Response(EventMediaSerializer(media).data, status=status.HTTP_201_CREATED)
