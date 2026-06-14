from rest_framework import serializers

from apps.accounts.serializers import UserProfileSerializer
from .models import Category, Tag, Event, Registration, Review, EventMedia


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]
        read_only_fields = ["slug"]


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]


class EventMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventMedia
        fields = ["id", "file", "uploaded_at"]
        read_only_fields = ["uploaded_at"]


class EventListSerializer(serializers.ModelSerializer):
    organizer = serializers.StringRelatedField()
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    registration_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id", "title", "organizer", "category", "tags",
            "status", "event_type", "start_date", "end_date",
            "location", "max_attendees", "registration_count", "created_at",
        ]

    def get_registration_count(self, obj):
        return getattr(obj, "registration_count_annotated", obj.confirmed_registration_count)


class EventDetailSerializer(serializers.ModelSerializer):
    organizer = UserProfileSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source="category",
        write_only=True, required=False, allow_null=True,
    )
    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), source="tags",
        many=True, write_only=True, required=False,
    )
    media = EventMediaSerializer(many=True, read_only=True)
    registration_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id", "title", "description", "organizer",
            "category", "category_id", "tags", "tag_ids",
            "status", "event_type", "start_date", "end_date",
            "location", "max_attendees", "registration_count",
            "media", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "organizer", "created_at", "updated_at"]

    def get_registration_count(self, obj):
        return getattr(obj, "registration_count_annotated", obj.confirmed_registration_count)

    def validate(self, attrs):
        start = attrs.get("start_date") or (self.instance.start_date if self.instance else None)
        end = attrs.get("end_date") or (self.instance.end_date if self.instance else None)
        if start and end and end <= start:
            raise serializers.ValidationError({"end_date": "end_date must be after start_date."})
        return attrs


class RegistrationSerializer(serializers.ModelSerializer):
    user = UserProfileSerializer(read_only=True)
    event_title = serializers.CharField(source="event.title", read_only=True)

    class Meta:
        model = Registration
        fields = ["id", "user", "event", "event_title", "status", "registered_at"]
        read_only_fields = ["id", "user", "event", "registered_at"]


class RegistrationStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Registration
        fields = ["id", "status"]


class ReviewSerializer(serializers.ModelSerializer):
    user = UserProfileSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ["id", "user", "event", "rating", "comment", "created_at"]
        read_only_fields = ["id", "user", "event", "created_at"]

    def validate_rating(self, value):
        if not (1 <= value <= 5):
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value


class EventStatsSerializer(serializers.Serializer):
    total_events = serializers.IntegerField()
    published_events = serializers.IntegerField()
    total_registrations = serializers.IntegerField()
    events_by_status = serializers.DictField(child=serializers.IntegerField())
    top_events = serializers.ListField(child=serializers.DictField())
