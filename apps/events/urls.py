from django.urls import path, include
from rest_framework_nested import routers

from .views import (
    EventViewSet, RegistrationViewSet, ReviewViewSet,
    EventMediaViewSet, CategoryViewSet, TagViewSet,
)

router = routers.DefaultRouter()
router.register(r"events", EventViewSet, basename="event")
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"tags", TagViewSet, basename="tag")

events_router = routers.NestedDefaultRouter(router, r"events", lookup="event")
events_router.register(r"registrations", RegistrationViewSet, basename="event-registration")
events_router.register(r"reviews", ReviewViewSet, basename="event-review")
events_router.register(r"media", EventMediaViewSet, basename="event-media")

urlpatterns = [
    path("", include(router.urls)),
    path("", include(events_router.urls)),
]
