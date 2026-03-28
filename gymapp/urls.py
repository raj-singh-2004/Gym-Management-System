from django.urls import path
from . import views

app_name = 'gymapp'

urlpatterns = [

    # Public
    path('', views.home, name='home'),
    path('contact/', views.submit_enquiry, name='submit_enquiry'),

    # Auth
    path('admin-login/', views.admin_login_view, name='admin_login'),
    path('login/', views.member_login_view, name='member_login'),
    path('logout/', views.logout_view, name='logout'),

    # Admin Panel
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # Admin - Members
    path('admin/members/', views.admin_members_list, name='admin_members_list'),
    path('admin/members/add/', views.admin_member_add, name='admin_member_add'),
    path('admin/members/<int:member_id>/edit/', views.admin_member_edit, name='admin_member_edit'),
    path('admin/members/<int:member_id>/delete/', views.admin_member_delete, name='admin_member_delete'),

    # Admin - Equipment
    path('admin/equipment/', views.admin_equipment_list, name='admin_equipment_list'),
    path('admin/equipment/add/', views.admin_equipment_add, name='admin_equipment_add'),
    path('admin/equipment/<int:equipment_id>/edit/', views.admin_equipment_edit, name='admin_equipment_edit'),
    path('admin/equipment/<int:equipment_id>/delete/', views.admin_equipment_delete, name='admin_equipment_delete'),

    # Admin - Enquiries
    path('admin/enquiries/', views.admin_enquiries_list, name='admin_enquiries_list'),
    path('admin/enquiries/<int:enquiry_id>/update-status/', views.admin_enquiry_update_status,
         name='admin_enquiry_update_status'),

    # TODO: Plans, Payments, Trainers, Attendance detail, Workout plan management, Feedback list, etc.

    # Member Panel
    path('member/dashboard/', views.member_dashboard, name='member_dashboard'),
    path('member/profile/', views.member_profile, name='member_profile'),
    path('member/profile/edit/', views.member_profile_edit, name='member_profile_edit'),
    path('member/change-password/', views.member_change_password, name='member_change_password'),
    path('member/membership/', views.member_membership, name='member_membership'),
    path('member/attendance/', views.member_attendance, name='member_attendance'),
    path('member/payments/', views.member_payments, name='member_payments'),
    path('member/workout-plans/', views.member_workout_plans, name='member_workout_plans'),
    path('member/feedback/', views.member_feedback, name='member_feedback'),


        # Admin - Membership Plans
    path('admin/plans/', views.admin_plans_list, name='admin_plans_list'),
    path('admin/plans/add/', views.admin_plan_add, name='admin_plan_add'),
    path('admin/plans/<int:plan_id>/edit/', views.admin_plan_edit, name='admin_plan_edit'),
    path('admin/plans/<int:plan_id>/delete/', views.admin_plan_delete, name='admin_plan_delete'),

    # Admin - Trainers
    path('admin/trainers/', views.admin_trainers_list, name='admin_trainers_list'),
    path('admin/trainers/add/', views.admin_trainer_add, name='admin_trainer_add'),
    path('admin/trainers/<int:trainer_id>/edit/', views.admin_trainer_edit, name='admin_trainer_edit'),
    path('admin/trainers/<int:trainer_id>/delete/', views.admin_trainer_delete, name='admin_trainer_delete'),

    # Admin - Payments
    path('admin/payments/', views.admin_payments_list, name='admin_payments_list'),
    path('admin/payments/add/', views.admin_payment_add, name='admin_payment_add'),

    # Admin - Attendance
    path('admin/attendance/', views.admin_attendance_list, name='admin_attendance_list'),
    path('admin/attendance/add/', views.admin_attendance_add, name='admin_attendance_add'),

    path('admin/feedbacks/', views.admin_feedbacks_list, name='admin_feedbacks_list'),

        # Admin - Workout Plans
    path('admin/workout-plans/', views.admin_workout_plans_list, name='admin_workout_plans_list'),
    path('admin/workout-plans/add/', views.admin_workout_plan_add, name='admin_workout_plan_add'),
    path('admin/workout-plans/<int:plan_id>/delete/', views.admin_workout_plan_delete, name='admin_workout_plan_delete'),



]
