from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    User,
    MembershipPlan,
    Trainer,
    MemberProfile,
    Equipment,
    Payment,
    Attendance,
    Enquiry,
    WorkoutPlan,
    Feedback,
)


class UserAdmin(BaseUserAdmin):
    # Django ke default UserAdmin ko extend kar rahe hain
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Role Info', {'fields': ('role',)}),
    )
    list_display = ('username', 'email', 'role', 'is_staff', 'is_superuser', 'is_active')
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active')


class MemberProfileAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'mobile', 'plan', 'join_date')
    search_fields = ('full_name', 'user__username', 'mobile')
    list_filter = ('plan', 'join_date')


class EquipmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'units', 'price', 'purchase_date', 'is_active')
    search_fields = ('name',)


class PaymentAdmin(admin.ModelAdmin):
    list_display = ('member', 'plan', 'amount', 'payment_date', 'mode', 'status')
    list_filter = ('mode', 'status', 'payment_date')
    search_fields = ('member__full_name',)


class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('member', 'date', 'time_in')
    list_filter = ('date',)
    search_fields = ('member__full_name',)


class EnquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'mobile', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('name', 'email', 'mobile')


class WorkoutPlanAdmin(admin.ModelAdmin):
    list_display = ('title', 'member', 'created_at')
    search_fields = ('title', 'member__full_name')


class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('member', 'created_at')
    search_fields = ('member__full_name',)


admin.site.register(User, UserAdmin)
admin.site.register(MembershipPlan)
admin.site.register(Trainer)
admin.site.register(MemberProfile, MemberProfileAdmin)
admin.site.register(Equipment, EquipmentAdmin)
admin.site.register(Payment, PaymentAdmin)
admin.site.register(Attendance, AttendanceAdmin)
admin.site.register(Enquiry, EnquiryAdmin)
admin.site.register(WorkoutPlan, WorkoutPlanAdmin)
admin.site.register(Feedback, FeedbackAdmin)
