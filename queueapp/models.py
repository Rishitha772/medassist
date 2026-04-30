from django.db import models


# 👤 USER MODEL (for login/signup)
class User(models.Model):
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=50)
    role = models.CharField(max_length=10)  # patient / doctor

    # 🆕 PROFILE FEATURES (ADDED)
    full_name = models.CharField(max_length=100, blank=True)
    age = models.IntegerField(null=True, blank=True)
    phone = models.CharField(max_length=15, blank=True)

    # 👨‍⚕️ Doctor-only fields
    specialization = models.CharField(max_length=100, blank=True)
    education = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.username


# PATIENT MODEL (improved)
class Patient(models.Model):
    name = models.CharField(max_length=100)

    symptom = models.CharField(max_length=100)

    # Optional temperature (important fix)
    temperature = models.FloatField(default=0, blank=True)

    duration = models.IntegerField()

    # Allow empty symptoms
    other_symptoms = models.CharField(max_length=200, blank=True)

    priority = models.IntegerField()
    token_number = models.IntegerField()

    booking_time = models.DateTimeField(auto_now_add=True)

    # Better status control
    status = models.CharField(
        max_length=20,
        default="waiting",
        choices=[
            ("waiting", "Waiting"),
            ("done", "Completed"),
        ]
    )

    # NEW FEATURES BELOW (SAFE ADDITIONS)

    # Link patient to user (profile tracking)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    # Visit type
    visit_type = models.CharField(
        max_length=20,
        default="new",
        choices=[
            ("new", "New Patient"),
            ("return", "Returning Patient"),
        ]
    )

    # Estimated wait stored (for analytics)
    estimated_wait = models.IntegerField(default=0)

    # Severity note (doctor input future feature)
    severity_note = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} (Token {self.token_number})"