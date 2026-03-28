from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum

from .models import (
    User,
    MemberProfile,
    Equipment,
    Enquiry,
    MembershipPlan,
    Payment,
    Attendance,
    WorkoutPlan,
    Feedback,
    Trainer,
)


# ======================
# Helper Decorators
# ======================
def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('gymapp:admin_login')
        if getattr(request.user, 'role', None) != 'ADMIN':
            messages.error(request, "You are not authorized to access admin panel.")
            return redirect('gymapp:home')
        return view_func(request, *args, **kwargs)
    return wrapper


def member_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('gymapp:member_login')
        if getattr(request.user, 'role', None) != 'MEMBER':
            messages.error(request, "You are not authorized to access member panel.")
            return redirect('gymapp:home')
        return view_func(request, *args, **kwargs)
    return wrapper


# ======================
# Public Views
# ======================
def home(request):
    """
    Simple home page + contact/enquiry form (POST).
    """
    if request.method == 'POST':
        # yahan se bhi enquiry le sakte ho (optional)
        name = request.POST.get('name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        message = request.POST.get('message')

        if name and message:
            Enquiry.objects.create(
                name=name,
                email=email or '',
                mobile=mobile or '',
                message=message
            )
            messages.success(request, "Thank you! Your enquiry has been submitted.")
        else:
            messages.error(request, "Please fill required fields.")

    return render(request, 'gymapp/home.html')


def submit_enquiry(request):
    """
    Separate contact page to submit enquiry (if you want).
    """
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        message = request.POST.get('message')

        if name and message:
            Enquiry.objects.create(
                name=name,
                email=email or '',
                mobile=mobile or '',
                message=message
            )
            messages.success(request, "Your enquiry has been submitted.")
            return redirect('gymapp:submit_enquiry')
        else:
            messages.error(request, "Please fill required fields.")

    return render(request, 'gymapp/home.html')  # ya alag template bhi rakh sakte ho


# ======================
# Auth Views
# ======================
def admin_login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None and getattr(user, 'role', None) == 'ADMIN':
            login(request, user)
            return redirect('gymapp:admin_dashboard')
        else:
            messages.error(request, "Invalid admin credentials.")
    return render(request, 'gymapp/admin_login.html')


def member_login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None and getattr(user, 'role', None) == 'MEMBER':
            login(request, user)
            return redirect('gymapp:member_dashboard')
        else:
            messages.error(request, "Invalid member credentials.")
    return render(request, 'gymapp/member_login.html')


def logout_view(request):
    logout(request)
    return redirect('gymapp:home')


# ======================
# Admin Panel
# ======================
@admin_required
def admin_dashboard(request):
    total_members = MemberProfile.objects.count()
    active_memberships = MemberProfile.objects.filter(membership_end__gte=timezone.now().date()).count()
    today_registrations = MemberProfile.objects.filter(join_date=timezone.now().date()).count()
    pending_payments = Payment.objects.filter(status='PENDING').count()

    context = {
        'total_members': total_members,
        'active_memberships': active_memberships,
        'today_registrations': today_registrations,
        'pending_payments': pending_payments,
    }
    return render(request, 'gymapp/admin_dashboard.html', context)


# ---------- Members Management ----------
@admin_required
def admin_members_list(request):
    search = request.GET.get('search', '')
    members = MemberProfile.objects.all().select_related('user', 'plan')

    if search:
        members = members.filter(full_name__icontains=search)

    context = {
        'members': members,
        'search': search,
    }
    return render(request, 'gymapp/admin_members_list.html', context)


@admin_required
def admin_member_add(request):
    plans = MembershipPlan.objects.all().order_by('duration_months')
    trainers = Trainer.objects.all().order_by('name')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        full_name = request.POST.get('full_name')
        mobile = request.POST.get('mobile')
        age = request.POST.get('age') or None
        gender = request.POST.get('gender')
        address = request.POST.get('address')
        join_date = request.POST.get('join_date') or timezone.now().date()

        plan_id = request.POST.get('plan_id')
        trainer_id = request.POST.get('trainer_id')

        # basic checks
        if not username or not password or not full_name:
            messages.error(request, "Username, password and full name are required.")
            return redirect('gymapp:admin_member_add')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('gymapp:admin_member_add')

        user = User.objects.create_user(
            username=username,
            password=password,
            role='MEMBER'
        )

        plan = MembershipPlan.objects.get(id=plan_id) if plan_id else None
        trainer = Trainer.objects.get(id=trainer_id) if trainer_id else None

        MemberProfile.objects.create(
            user=user,
            full_name=full_name,
            mobile=mobile or '',
            age=age,
            gender=gender or '',
            address=address or '',
            join_date=join_date,
            plan=plan,
            trainer=trainer
        )

        messages.success(request, "Member created successfully.")
        return redirect('gymapp:admin_members_list')

    return render(request, 'gymapp/admin_member_form.html', {
        'mode': 'add',
        'plans': plans,
        'trainers': trainers,
    })


@admin_required
def admin_member_edit(request, member_id):
    member = get_object_or_404(MemberProfile, id=member_id)
    plans = MembershipPlan.objects.all().order_by('duration_months')
    trainers = Trainer.objects.all().order_by('name')

    if request.method == 'POST':
        member.full_name = request.POST.get('full_name')
        member.mobile = request.POST.get('mobile')
        member.age = request.POST.get('age') or None
        member.gender = request.POST.get('gender')
        member.address = request.POST.get('address')

        join_date = request.POST.get('join_date')
        if join_date:
            member.join_date = join_date

        plan_id = request.POST.get('plan_id')
        trainer_id = request.POST.get('trainer_id')

        member.plan = MembershipPlan.objects.get(id=plan_id) if plan_id else None
        member.trainer = Trainer.objects.get(id=trainer_id) if trainer_id else None

        member.save()
        messages.success(request, "Member updated successfully.")
        return redirect('gymapp:admin_members_list')

    context = {
        'mode': 'edit',
        'member': member,
        'plans': plans,
        'trainers': trainers,
    }
    return render(request, 'gymapp/admin_member_form.html', context)



@admin_required
def admin_member_delete(request, member_id):
    member = get_object_or_404(MemberProfile, id=member_id)
    if request.method == 'POST':
        # user bhi delete kar dete hain
        user = member.user
        member.delete()
        user.delete()
        messages.success(request, "Member deleted successfully.")
        return redirect('gymapp:admin_members_list')

    # simple confirm page nahi banaya; direct list se POST bhejna hai
    return redirect('gymapp:admin_members_list')


# ---------- Equipment Management ----------
# @admin_required
# def admin_equipment_list(request):
#     equipments = Equipment.objects.all()
#     context = {
#         'equipments': equipments
#     }
#     return render(request, 'gymapp/admin_equipment_list.html', context)

from django.db.models import Sum
from django.shortcuts import render

@admin_required
def admin_equipment_list(request):
    equipments = Equipment.objects.all().order_by("-id")

    totals = equipments.aggregate(
        total_units=Sum("units"),
        total_investment=Sum("price"),
    )

    context = {
        "equipments": equipments,
        "total_units": totals["total_units"] or 0,
        "total_investment": totals["total_investment"] or 0,
    }
    return render(request, "gymapp/admin_equipment_list.html", context)



@admin_required
def admin_equipment_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        units = request.POST.get('units') or 0
        price = request.POST.get('price') or 0
        purchase_date = request.POST.get('purchase_date') or timezone.now().date()

        if not name:
            messages.error(request, "Name is required.")
            return redirect('gymapp:admin_equipment_add')

        Equipment.objects.create(
            name=name,
            units=units,
            price=price,
            purchase_date=purchase_date
        )
        messages.success(request, "Equipment added successfully.")
        return redirect('gymapp:admin_equipment_list')

    return render(request, 'gymapp/admin_equipment_form.html', {'mode': 'add'})


@admin_required
def admin_equipment_edit(request, equipment_id):
    equipment = get_object_or_404(Equipment, id=equipment_id)

    if request.method == 'POST':
        equipment.name = request.POST.get('name')
        equipment.units = request.POST.get('units') or 0
        equipment.price = request.POST.get('price') or 0

        purchase_date = request.POST.get('purchase_date')
        if purchase_date:
            equipment.purchase_date = purchase_date

        equipment.save()
        messages.success(request, "Equipment updated successfully.")
        return redirect('gymapp:admin_equipment_list')

    context = {
        'mode': 'edit',
        'equipment': equipment,
    }
    return render(request, 'gymapp/admin_equipment_form.html', context)


@admin_required
def admin_equipment_delete(request, equipment_id):
    equipment = get_object_or_404(Equipment, id=equipment_id)
    if request.method == 'POST':
        equipment.delete()
        messages.success(request, "Equipment deleted successfully.")
        return redirect('gymapp:admin_equipment_list')
    return redirect('gymapp:admin_equipment_list')


# ---------- Enquiries ----------
@admin_required
def admin_enquiries_list(request):
    enquiries = Enquiry.objects.all().order_by('-created_at')
    return render(request, 'gymapp/admin_enquiries_list.html', {'enquiries': enquiries})


@admin_required
def admin_enquiry_update_status(request, enquiry_id):
    if request.method == 'POST':
        status = request.POST.get('status')
        enquiry = get_object_or_404(Enquiry, id=enquiry_id)
        if status in ['NEW', 'SEEN', 'RESOLVED']:
            enquiry.status = status
            enquiry.save()
            messages.success(request, "Enquiry status updated.")
    return redirect('gymapp:admin_enquiries_list')


# ======================
# Member Panel Views
# ======================
@member_required
def member_dashboard(request):
    member = request.user.member_profile
    # basic info for dashboard
    total_attendance = member.attendances.count()
    total_payments = member.payments.count()
    workout_count = member.workout_plans.count()

    context = {
        'member': member,
        'total_attendance': total_attendance,
        'total_payments': total_payments,
        'workout_count': workout_count,
    }
    return render(request, 'gymapp/member_dashboard.html', context)


@member_required
def member_profile(request):
    member = request.user.member_profile
    return render(request, 'gymapp/member_profile.html', {'member': member})


@member_required
def member_profile_edit(request):
    member = request.user.member_profile

    if request.method == 'POST':
        member.full_name = request.POST.get('full_name')
        member.mobile = request.POST.get('mobile')
        member.age = request.POST.get('age') or None
        member.gender = request.POST.get('gender')
        member.address = request.POST.get('address')
        member.save()
        messages.success(request, "Profile updated successfully.")
        return redirect('gymapp:member_profile')

    return render(request, 'gymapp/member_profile_edit.html', {'member': member})


@member_required
def member_change_password(request):
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        if not request.user.check_password(current_password):
            messages.error(request, "Current password is incorrect.")
            return redirect('gymapp:member_change_password')

        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return redirect('gymapp:member_change_password')

        request.user.set_password(new_password)
        request.user.save()
        messages.success(request, "Password changed successfully. Please log in again.")
        return redirect('gymapp:member_login')

    return render(request, 'gymapp/member_change_password.html')



@member_required
def member_membership(request):
    member = request.user.member_profile
    days_remaining = None
    total_paid = 0
    remaining = None

    if member.membership_end:
        days_remaining = (member.membership_end - timezone.now().date()).days

    if member.plan:
        agg = Payment.objects.filter(
            member=member,
            plan=member.plan,
            status='PAID'
        ).aggregate(total=Sum('amount'))
        total_paid = agg['total'] or 0

        if member.plan.fee:
            remaining = float(member.plan.fee) - float(total_paid)

    context = {
        'member': member,
        'days_remaining': days_remaining,
        'total_paid': total_paid,
        'remaining': remaining,
    }
    return render(request, 'gymapp/member_membership.html', context)




@member_required
def member_attendance(request):
    member = request.user.member_profile
    attendances = member.attendances.all().order_by('-date')
    return render(request, 'gymapp/member_attendance.html', {'attendances': attendances})


@member_required
def member_payments(request):
    member = request.user.member_profile
    payments = member.payments.all().order_by('-payment_date')
    return render(request, 'gymapp/member_payments.html', {'payments': payments})


@member_required
def member_workout_plans(request):
    member = request.user.member_profile
    plans = member.workout_plans.all().order_by('-created_at')
    return render(request, 'gymapp/member_workout_plans.html', {'plans': plans})


@member_required
def member_feedback(request):
    member = request.user.member_profile

    if request.method == 'POST':
        message_text = request.POST.get('message')
        if message_text:
            Feedback.objects.create(member=member, message=message_text)
            messages.success(request, "Feedback submitted. Thank you!")
            return redirect('gymapp:member_feedback')
        else:
            messages.error(request, "Please enter feedback message.")

    feedbacks = member.feedbacks.all().order_by('-created_at')
    return render(request, 'gymapp/member_feedback.html', {'feedbacks': feedbacks})


@admin_required
def admin_plans_list(request):
    plans = MembershipPlan.objects.all().order_by('duration_months')
    return render(request, 'gymapp/admin_plans_list.html', {'plans': plans})


@admin_required
def admin_plan_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        duration_months = request.POST.get('duration_months') or 0
        fee = request.POST.get('fee') or 0
        description = request.POST.get('description')

        if not name or not duration_months:
            messages.error(request, "Plan name and duration are required.")
            return redirect('gymapp:admin_plan_add')

        MembershipPlan.objects.create(
            name=name,
            duration_months=int(duration_months),
            fee=fee,
            description=description or ''
        )
        messages.success(request, "Plan created successfully.")
        return redirect('gymapp:admin_plans_list')

    return render(request, 'gymapp/admin_plan_form.html', {'mode': 'add'})


@admin_required
def admin_plan_edit(request, plan_id):
    plan = get_object_or_404(MembershipPlan, id=plan_id)

    if request.method == 'POST':
        plan.name = request.POST.get('name')
        plan.duration_months = request.POST.get('duration_months') or 0
        plan.fee = request.POST.get('fee') or 0
        plan.description = request.POST.get('description') or ''
        plan.save()

        messages.success(request, "Plan updated successfully.")
        return redirect('gymapp:admin_plans_list')

    context = {
        'mode': 'edit',
        'plan': plan,
    }
    return render(request, 'gymapp/admin_plan_form.html', context)


@admin_required
def admin_plan_delete(request, plan_id):
    plan = get_object_or_404(MembershipPlan, id=plan_id)
    if request.method == 'POST':
        plan.delete()
        messages.success(request, "Plan deleted successfully.")
        return redirect('gymapp:admin_plans_list')
    return redirect('gymapp:admin_plans_list')


@admin_required
def admin_trainers_list(request):
    trainers = Trainer.objects.all()
    return render(request, 'gymapp/admin_trainers_list.html', {'trainers': trainers})


@admin_required
def admin_trainer_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        mobile = request.POST.get('mobile')
        specialization = request.POST.get('specialization')
        shift_timing = request.POST.get('shift_timing')

        if not name:
            messages.error(request, "Trainer name is required.")
            return redirect('gymapp:admin_trainer_add')

        Trainer.objects.create(
            name=name,
            mobile=mobile or '',
            specialization=specialization or '',
            shift_timing=shift_timing or ''
        )
        messages.success(request, "Trainer added successfully.")
        return redirect('gymapp:admin_trainers_list')

    return render(request, 'gymapp/admin_trainer_form.html', {'mode': 'add'})


@admin_required
def admin_trainer_edit(request, trainer_id):
    trainer = get_object_or_404(Trainer, id=trainer_id)

    if request.method == 'POST':
        trainer.name = request.POST.get('name')
        trainer.mobile = request.POST.get('mobile')
        trainer.specialization = request.POST.get('specialization')
        trainer.shift_timing = request.POST.get('shift_timing')
        trainer.save()

        messages.success(request, "Trainer updated successfully.")
        return redirect('gymapp:admin_trainers_list')

    context = {
        'mode': 'edit',
        'trainer': trainer,
    }
    return render(request, 'gymapp/admin_trainer_form.html', context)


@admin_required
def admin_trainer_delete(request, trainer_id):
    trainer = get_object_or_404(Trainer, id=trainer_id)
    if request.method == 'POST':
        trainer.delete()
        messages.success(request, "Trainer deleted successfully.")
        return redirect('gymapp:admin_trainers_list')
    return redirect('gymapp:admin_trainers_list')


@admin_required
def admin_payments_list(request):
    member_id = request.GET.get('member')
    status = request.GET.get('status')

    payments = Payment.objects.select_related('member', 'plan').all().order_by('-payment_date')

    if member_id:
        payments = payments.filter(member_id=member_id)
    if status in ['PAID', 'PENDING']:
        payments = payments.filter(status=status)

    members = MemberProfile.objects.all().order_by('full_name')

    context = {
        'payments': payments,
        'members': members,
        'selected_member': int(member_id) if member_id else None,
        'selected_status': status,
    }
    return render(request, 'gymapp/admin_payments_list.html', context)

from datetime import timedelta
@admin_required
def admin_payment_add(request):
    members = MemberProfile.objects.all().order_by('full_name')
    plans = MembershipPlan.objects.all().order_by('duration_months')

    if request.method == 'POST':
        member_id = request.POST.get('member_id')
        plan_id = request.POST.get('plan_id')
        amount = request.POST.get('amount') or 0
        payment_date = request.POST.get('payment_date') or timezone.now().date()
        mode = request.POST.get('mode') or 'CASH'
        status = request.POST.get('status') or 'PAID'
        notes = request.POST.get('notes')

        set_membership = request.POST.get('set_membership')  # 'on' if checked
        membership_start = request.POST.get('membership_start')

        if not member_id:
            messages.error(request, "Please select a member.")
            return redirect('gymapp:admin_payment_add')

        member = get_object_or_404(MemberProfile, id=member_id)
        plan = None
        if plan_id:
            plan = get_object_or_404(MembershipPlan, id=plan_id)

        # convert amount to float for calculation
        try:
            amount_value = float(amount)
        except ValueError:
            messages.error(request, "Invalid amount.")
            return redirect('gymapp:admin_payment_add')

        # ==== Overpayment check ====
        if plan and plan.fee:
            total_paid = Payment.objects.filter(
                member=member,
                plan=plan,
                status='PAID'
            ).aggregate(total=Sum('amount'))['total'] or 0

            total_paid_value = float(total_paid)
            plan_fee_value = float(plan.fee)
            new_total = total_paid_value + amount_value

            if new_total > plan_fee_value:
                remaining = plan_fee_value - total_paid_value
                messages.error(
                    request,
                    f"This payment exceeds plan fee. Remaining amount for this plan is {remaining} only."
                )
                return redirect('gymapp:admin_payment_add')

        payment = Payment.objects.create(
            member=member,
            plan=plan,
            amount=amount,
            payment_date=payment_date,
            mode=mode,
            status=status,
            notes=notes or ''
        )

        # Optional: membership dates auto-set
        if set_membership == 'on' and plan and membership_start:
            try:
                start_date = timezone.datetime.strptime(membership_start, '%Y-%m-%d').date()
            except ValueError:
                start_date = timezone.now().date()

            duration_days = plan.duration_months * 30  # simple approx
            end_date = start_date + timedelta(days=duration_days)

            member.plan = plan
            member.membership_start = start_date
            member.membership_end = end_date
            member.save()

        messages.success(request, "Payment recorded successfully.")
        return redirect('gymapp:admin_payments_list')

    context = {
        'members': members,
        'plans': plans,
    }
    return render(request, 'gymapp/admin_payment_form.html', context)



@admin_required
def admin_attendance_list(request):
    today = timezone.now().date()

    date_str = request.GET.get('date')
    if date_str:
        try:
            selected_date = timezone.datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            selected_date = today
    else:
        selected_date = today

    attendances = Attendance.objects.select_related('member').filter(date=selected_date)

    members = MemberProfile.objects.all().order_by('full_name')
    member_id = request.GET.get('member')
    if member_id:
        attendances = attendances.filter(member_id=member_id)

    context = {
        'attendances': attendances,
        'today': today,
        'selected_date': selected_date.strftime('%Y-%m-%d'),
        'members': members,
        'selected_member': int(member_id) if member_id else None,
    }
    return render(request, 'gymapp/admin_attendance_list.html', context)



@admin_required
def admin_attendance_add(request):
    members = MemberProfile.objects.all().order_by('full_name')

    if request.method == 'POST':
        member_id = request.POST.get('member_id')
        date_str = request.POST.get('date') or None
        time_in_str = request.POST.get('time_in') or None

        if not member_id:
            messages.error(request, "Please select a member.")
            return redirect('gymapp:admin_attendance_add')

        member = get_object_or_404(MemberProfile, id=member_id)

        if date_str:
            try:
                date = timezone.datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                date = timezone.now().date()
        else:
            date = timezone.now().date()

        time_in = None
        if time_in_str:
            try:
                time_in = timezone.datetime.strptime(time_in_str, '%H:%M').time()
            except ValueError:
                time_in = None

        # unique_together: member + date, so get_or_create use kar rahe
        attendance, created = Attendance.objects.get_or_create(
            member=member,
            date=date,
            defaults={'time_in': time_in}
        )
        if not created:
            attendance.time_in = time_in
            attendance.save()

        messages.success(request, "Attendance marked successfully.")
        return redirect('gymapp:admin_attendance_list')

    return render(request, 'gymapp/admin_attendance_form.html', {'members': members})


@admin_required
def admin_feedbacks_list(request):
    member_id = request.GET.get('member')
    feedbacks = Feedback.objects.select_related('member').all().order_by('-created_at')
    members = MemberProfile.objects.all().order_by('full_name')

    if member_id:
        feedbacks = feedbacks.filter(member_id=member_id)

    context = {
        'feedbacks': feedbacks,
        'members': members,
        'selected_member': int(member_id) if member_id else None,
    }
    return render(request, 'gymapp/admin_feedbacks_list.html', context)


@admin_required
def admin_workout_plans_list(request):
    member_id = request.GET.get('member')
    plans = WorkoutPlan.objects.select_related('member').all().order_by('-created_at')
    members = MemberProfile.objects.all().order_by('full_name')

    if member_id:
        plans = plans.filter(member_id=member_id)

    context = {
        'plans': plans,
        'members': members,
        'selected_member': int(member_id) if member_id else None,
    }
    return render(request, 'gymapp/admin_workout_plans_list.html', context)


@admin_required
def admin_workout_plan_add(request):
    members = MemberProfile.objects.all().order_by('full_name')

    if request.method == 'POST':
        member_id = request.POST.get('member_id')
        title = request.POST.get('title')
        description = request.POST.get('description')

        if not member_id or not title:
            messages.error(request, "Member and title are required.")
            return redirect('gymapp:admin_workout_plan_add')

        member = get_object_or_404(MemberProfile, id=member_id)

        WorkoutPlan.objects.create(
            member=member,
            title=title,
            description=description or ''
        )
        messages.success(request, "Workout plan added successfully.")
        return redirect('gymapp:admin_workout_plans_list')

    return render(request, 'gymapp/admin_workout_plan_form.html', {'members': members})


@admin_required
def admin_workout_plan_delete(request, plan_id):
    plan = get_object_or_404(WorkoutPlan, id=plan_id)
    if request.method == 'POST':
        plan.delete()
        messages.success(request, "Workout plan deleted.")
        return redirect('gymapp:admin_workout_plans_list')
    return redirect('gymapp:admin_workout_plans_list')




