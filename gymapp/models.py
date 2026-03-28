from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.conf import settings



# ==========================
# 1. Custom User Model
# ==========================
class User(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('MEMBER', 'Member'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='MEMBER')

    # Example: "pankaj (Admin)"
    def __str__(self):
        return f"{self.username} ({self.role})"


# ==========================
# 2. Membership Plan
# ==========================
class MembershipPlan(models.Model):
    name = models.CharField(max_length=100)  # Monthly, Quarterly, Yearly, etc.
    duration_months = models.PositiveIntegerField()  # e.g. 1, 3, 12
    fee = models.DecimalField(max_digits=8, decimal_places=2)  # 9999.99 etc.
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} - {self.duration_months} month(s)"


# ==========================
# 3. Trainer
# ==========================
class Trainer(models.Model):
    name = models.CharField(max_length=150)
    mobile = models.CharField(max_length=15)
    specialization = models.CharField(max_length=150, blank=True)  # e.g. Weight Training, Cardio
    shift_timing = models.CharField(max_length=100, blank=True)  # e.g. "6 AM - 10 AM"

    def __str__(self):
        return self.name


# ==========================
# 4. Member Profile
# (Admin se add/update hoga)
# ==========================
class MemberProfile(models.Model):
    GENDER_CHOICES = (
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='member_profile'
    )
    full_name = models.CharField(max_length=150)
    mobile = models.CharField(max_length=15)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    address = models.TextField(blank=True)
    join_date = models.DateField(default=timezone.now)

    # Current membership info
    plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='members'
    )
    trainer = models.ForeignKey(
        Trainer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='members'
    )
    membership_start = models.DateField(null=True, blank=True)
    membership_end = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.full_name} ({self.user.username})"


# ==========================
# 5. Equipment
# (dumbbell, treadmill, etc.)
# ==========================
class Equipment(models.Model):
    name = models.CharField(max_length=150)              # e.g. Dumbbell
    units = models.PositiveIntegerField(default=1)       # e.g. 10
    price = models.DecimalField(max_digits=10, decimal_places=2)  # total cost
    purchase_date = models.DateField(default=timezone.now)
    is_active = models.BooleanField(default=True)        # if removed/sold, mark False

    def __str__(self):
        return f"{self.name} ({self.units} units)"


# ==========================
# 6. Payment / Fees
# ==========================
class Payment(models.Model):
    PAYMENT_MODE_CHOICES = (
        ('CASH', 'Cash'),
        ('ONLINE', 'Online'),
    )

    PAYMENT_STATUS_CHOICES = (
        ('PAID', 'Paid'),
        ('PENDING', 'Pending'),
    )

    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.CASCADE,
        related_name='payments'
    )
    plan = models.ForeignKey(
        MembershipPlan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments'
    )
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    payment_date = models.DateField(default=timezone.now)
    mode = models.CharField(max_length=10, choices=PAYMENT_MODE_CHOICES, default='CASH')
    status = models.CharField(max_length=10, choices=PAYMENT_STATUS_CHOICES, default='PAID')
    notes = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.member.full_name} - {self.amount} ({self.status})"


# ==========================
# 7. Attendance
# ==========================
class Attendance(models.Model):
    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.CASCADE,
        related_name='attendances'
    )
    date = models.DateField(default=timezone.now)
    time_in = models.TimeField(null=True, blank=True)

    class Meta:
        unique_together = ('member', 'date')  # ek member ka ek hi record per day

    def __str__(self):
        return f"{self.member.full_name} - {self.date}"


# ==========================
# 8. Enquiry / Contact
# (front page se aayega)
# ==========================
class Enquiry(models.Model):
    ENQUIRY_STATUS_CHOICES = (
        ('NEW', 'New'),
        ('SEEN', 'Seen'),
        ('RESOLVED', 'Resolved'),
    )

    name = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    mobile = models.CharField(max_length=15, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=10,
        choices=ENQUIRY_STATUS_CHOICES,
        default='NEW'
    )

    def __str__(self):
        return f"Enquiry from {self.name} ({self.status})"


# ==========================
# 9. Workout / Diet Plan
# (Admin member ke liye note set karega)
# ==========================
class WorkoutPlan(models.Model):
    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.CASCADE,
        related_name='workout_plans'
    )
    title = models.CharField(max_length=150)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.member.full_name}"


# ==========================
# 10. Feedback / Suggestions
# ==========================
class Feedback(models.Model):
    member = models.ForeignKey(
        MemberProfile,
        on_delete=models.CASCADE,
        related_name='feedbacks'
    )
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback by {self.member.full_name} on {self.created_at.date()}"
    


