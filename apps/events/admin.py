from django.contrib import admin
from .models import Category, Tag, Event, Registration, Review, EventMedia


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name"]


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ["name"]
    search_fields = ["name"]


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ["title", "organizer", "category", "status", "event_type", "start_date", "max_attendees"]
    list_filter = ["status", "event_type", "category"]
    search_fields = ["title", "description", "organizer__username"]
    date_hierarchy = "start_date"
    readonly_fields = ["created_at", "updated_at"]


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ["user", "event", "status", "registered_at"]
    list_filter = ["status"]
    search_fields = ["user__username", "event__title"]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["user", "event", "rating", "created_at"]
    list_filter = ["rating"]
    search_fields = ["user__username", "event__title"]


@admin.register(EventMedia)
class EventMediaAdmin(admin.ModelAdmin):
    list_display = ["event", "file", "uploaded_at"]
