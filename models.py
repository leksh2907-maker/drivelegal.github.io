from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    phone      = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.user.email})"


class QueryHistory(models.Model):
    user     = models.ForeignKey(User, on_delete=models.CASCADE, related_name="queries")
    question = models.TextField()
    answer   = models.TextField()
    language = models.CharField(max_length=10, default="en-US")
    asked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-asked_at"]

    def __str__(self):
        return f"{self.user.email} — {self.question[:60]}"


class Complaint(models.Model):
    SEVERITY_CHOICES = [
        ("low",    "Low"),
        ("medium", "Medium"),
        ("high",   "High"),
    ]
    TYPE_CHOICES = [
        ("against-public", "Road Violation"),
        ("against-police", "Police Misconduct"),
        ("road-hazard",    "Road Hazard"),
    ]
    STATUS_CHOICES = [
        ("pending",  "Pending"),
        ("review",   "In Review"),
        ("resolved", "Resolved"),
        ("rejected", "Rejected"),
    ]

    # Meta
    complaint_id   = models.CharField(max_length=20, unique=True)
    complaint_type = models.CharField(max_length=30, choices=TYPE_CHOICES)
    category       = models.CharField(max_length=40)
    severity       = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    submitted_at   = models.DateTimeField(auto_now_add=True)

    # Incident details
    incident_date  = models.DateField()
    incident_time  = models.TimeField(null=True, blank=True)
    state          = models.CharField(max_length=50)
    city           = models.CharField(max_length=80)
    landmark       = models.CharField(max_length=200, blank=True)
    description    = models.TextField()
    witnesses      = models.CharField(max_length=200, blank=True)
    authority      = models.CharField(max_length=60,  blank=True)

    # Vehicle / Officer info
    vehicle_number = models.CharField(max_length=20,  blank=True)
    vehicle_type   = models.CharField(max_length=40,  blank=True)
    officer_badge  = models.CharField(max_length=40,  blank=True)
    police_station = models.CharField(max_length=100, blank=True)
    fine_demanded  = models.CharField(max_length=20,  blank=True)
    legal_fine     = models.CharField(max_length=20,  blank=True)

    # Evidence
    footage        = models.CharField(max_length=40,  blank=True)
    ref_number     = models.CharField(max_length=100, blank=True)

    # Complainant
    is_anonymous   = models.BooleanField(default=False)
    your_name      = models.CharField(max_length=100, blank=True)
    your_phone     = models.CharField(max_length=15,  blank=True)
    your_email     = models.EmailField(blank=True)
    aadhaar_last4  = models.CharField(max_length=4,   blank=True)

    # Status
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    admin_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.complaint_id} — {self.category} ({self.city})"