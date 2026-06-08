from django.contrib import admin
from .models import UserProfile, QueryHistory, Complaint


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display   = ("user", "phone", "created_at")
    search_fields  = ("user__email", "user__first_name", "phone")
    readonly_fields = ("created_at",)


@admin.register(QueryHistory)
class QueryHistoryAdmin(admin.ModelAdmin):
    list_display   = ("user", "short_question", "language", "asked_at")
    list_filter    = ("language", "asked_at")
    search_fields  = ("user__email", "question")
    readonly_fields = ("asked_at",)

    @admin.display(description="Question")
    def short_question(self, obj):
        return obj.question[:80]


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display   = (
        "complaint_id", "complaint_type", "category",
        "severity", "city", "state", "status", "submitted_at",
    )
    list_filter    = ("complaint_type", "severity", "status", "state", "submitted_at")
    search_fields  = (
        "complaint_id", "your_name", "your_phone",
        "your_email", "vehicle_number", "city", "description",
    )
    readonly_fields = ("complaint_id", "submitted_at")
    fieldsets = (
        ("Complaint Meta", {
            "fields": ("complaint_id", "complaint_type", "category", "severity", "status", "admin_notes"),
        }),
        ("Incident Info", {
            "fields": ("incident_date", "incident_time", "state", "city", "landmark", "description", "witnesses", "authority"),
        }),
        ("Vehicle / Officer", {
            "fields": ("vehicle_number", "vehicle_type", "officer_badge", "police_station", "fine_demanded", "legal_fine"),
        }),
        ("Evidence", {
            "fields": ("footage", "ref_number"),
        }),
        ("Complainant", {
            "fields": ("is_anonymous", "your_name", "your_phone", "your_email", "aadhaar_last4"),
        }),
        ("Timestamps", {
            "fields": ("submitted_at",),
        }),
    )