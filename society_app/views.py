"""
SAGAR NITESH AUTOMATIONS — Views
All views for Society Management System
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Sum, Count
from django.http import JsonResponse
from datetime import date

from .models import User, Flat, Maintenance, Complaint, Notice, Visitor
from .forms import (
    LoginForm, RegisterForm, ProfileUpdateForm, UserAdminForm,
    FlatForm, MaintenanceForm, ComplaintForm, ComplaintUpdateForm,
    NoticeForm, VisitorForm
)
from .decorators import admin_required, resident_required, security_required


# ═══════════════════════════════════════════════
# PUBLIC VIEWS
# ═══════════════════════════════════════════════

def home(request):
    """Public landing page."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')


def user_login(request):
    """Login view with role detection."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html', {'form': form})


def user_register(request):
    """Public registration for residents and security."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    form = RegisterForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Account created! Welcome, {user.get_full_name() or user.username}.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')

    return render(request, 'register.html', {'form': form})


def user_logout(request):
    """Logout and redirect to login page."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


# ═══════════════════════════════════════════════
# DASHBOARD ROUTER
# ═══════════════════════════════════════════════

@login_required
def dashboard(request):
    """Route user to role-specific dashboard."""
    role = request.user.role
    if role == 'admin':
        return redirect('admin_dashboard')
    elif role == 'resident':
        return redirect('resident_dashboard')
    elif role == 'security':
        return redirect('security_dashboard')
    return redirect('login')


# ═══════════════════════════════════════════════
# ADMIN VIEWS
# ═══════════════════════════════════════════════

@admin_required
def admin_dashboard(request):
    """Admin analytics dashboard."""
    today = date.today()
    total_residents  = User.objects.filter(role='resident').count()
    total_flats      = Flat.objects.count()
    occupied_flats   = Flat.objects.filter(is_occupied=True).count()
    open_complaints  = Complaint.objects.filter(status='open').count()
    pending_maint    = Maintenance.objects.filter(status='pending').count()
    monthly_collected= Maintenance.objects.filter(
        status='paid', year=today.year,
        month=today.strftime('%B')
    ).aggregate(total=Sum('amount'))['total'] or 0
    active_visitors  = Visitor.objects.filter(status='inside').count()
    recent_complaints= Complaint.objects.select_related('resident').order_by('-created_at')[:5]
    recent_notices   = Notice.objects.order_by('-created_at')[:4]
    recent_visitors  = Visitor.objects.order_by('-entry_time')[:5]

    # Chart data — monthly maintenance for past 6 months
    months = ['October','November','December','January','February','March']
    chart_data = []
    for m in months:
        total = Maintenance.objects.filter(status='paid', month=m).aggregate(s=Sum('amount'))['s'] or 0
        chart_data.append(float(total))

    context = {
        'total_residents': total_residents,
        'total_flats': total_flats,
        'occupied_flats': occupied_flats,
        'vacant_flats': total_flats - occupied_flats,
        'open_complaints': open_complaints,
        'pending_maint': pending_maint,
        'monthly_collected': monthly_collected,
        'active_visitors': active_visitors,
        'recent_complaints': recent_complaints,
        'recent_notices': recent_notices,
        'recent_visitors': recent_visitors,
        'chart_labels': months,
        'chart_data': chart_data,
    }
    return render(request, 'admin/dashboard.html', context)


# ── RESIDENTS MANAGEMENT ──
@admin_required
def admin_residents(request):
    q = request.GET.get('q', '')
    users = User.objects.filter(role='resident')
    if q:
        users = users.filter(Q(username__icontains=q) | Q(email__icontains=q) | Q(flat__icontains=q))
    return render(request, 'admin/residents.html', {'users': users, 'q': q})


@admin_required
def admin_add_resident(request):
    form = UserAdminForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.set_password('resident123')   # default password
        user.save()
        messages.success(request, f'Resident {user.username} added. Default password: resident123')
        return redirect('admin_residents')
    return render(request, 'admin/resident_form.html', {'form': form, 'action': 'Add'})


@admin_required
def admin_edit_resident(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = UserAdminForm(request.POST or None, instance=user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Resident updated.')
        return redirect('admin_residents')
    return render(request, 'admin/resident_form.html', {'form': form, 'action': 'Edit', 'obj': user})


@admin_required
def admin_delete_resident(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.delete()
        messages.success(request, 'Resident deleted.')
        return redirect('admin_residents')
    return render(request, 'admin/confirm_delete.html', {'obj': user, 'type': 'Resident'})


# ── FLATS MANAGEMENT ──
@admin_required
def admin_flats(request):
    q = request.GET.get('q', '')
    flats = Flat.objects.select_related('owner').all()
    if q:
        flats = flats.filter(Q(flat_number__icontains=q) | Q(block__icontains=q))
    return render(request, 'admin/flats.html', {'flats': flats, 'q': q})


@admin_required
def admin_add_flat(request):
    form = FlatForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Flat added.')
        return redirect('admin_flats')
    return render(request, 'admin/flat_form.html', {'form': form, 'action': 'Add'})


@admin_required
def admin_edit_flat(request, pk):
    flat = get_object_or_404(Flat, pk=pk)
    form = FlatForm(request.POST or None, instance=flat)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Flat updated.')
        return redirect('admin_flats')
    return render(request, 'admin/flat_form.html', {'form': form, 'action': 'Edit', 'obj': flat})


@admin_required
def admin_delete_flat(request, pk):
    flat = get_object_or_404(Flat, pk=pk)
    if request.method == 'POST':
        flat.delete()
        messages.success(request, 'Flat deleted.')
        return redirect('admin_flats')
    return render(request, 'admin/confirm_delete.html', {'obj': flat, 'type': 'Flat'})


# ── MAINTENANCE MANAGEMENT ──
@admin_required
def admin_maintenance(request):
    q = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    records = Maintenance.objects.select_related('flat', 'resident').all()
    if q:
        records = records.filter(Q(flat__flat_number__icontains=q) | Q(month__icontains=q))
    if status_filter:
        records = records.filter(status=status_filter)
    total_collected = records.filter(status='paid').aggregate(t=Sum('amount'))['t'] or 0
    return render(request, 'admin/maintenance.html', {
        'records': records, 'q': q, 'status_filter': status_filter,
        'total_collected': total_collected
    })


@admin_required
def admin_add_maintenance(request):
    form = MaintenanceForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Maintenance record added.')
        return redirect('admin_maintenance')
    return render(request, 'admin/maintenance_form.html', {'form': form, 'action': 'Add'})


@admin_required
def admin_edit_maintenance(request, pk):
    record = get_object_or_404(Maintenance, pk=pk)
    form = MaintenanceForm(request.POST or None, instance=record)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Record updated.')
        return redirect('admin_maintenance')
    return render(request, 'admin/maintenance_form.html', {'form': form, 'action': 'Edit', 'obj': record})


@admin_required
def admin_mark_paid(request, pk):
    """Quick action to mark a maintenance record as paid."""
    record = get_object_or_404(Maintenance, pk=pk)
    record.status = 'paid'
    record.payment_date = date.today()
    record.save()
    messages.success(request, f'Marked {record.flat} — {record.month} as Paid.')
    return redirect('admin_maintenance')


@admin_required
def admin_delete_maintenance(request, pk):
    record = get_object_or_404(Maintenance, pk=pk)
    if request.method == 'POST':
        record.delete()
        messages.success(request, 'Record deleted.')
        return redirect('admin_maintenance')
    return render(request, 'admin/confirm_delete.html', {'obj': record, 'type': 'Maintenance Record'})


# ── COMPLAINTS MANAGEMENT ──
@admin_required
def admin_complaints(request):
    q = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    complaints = Complaint.objects.select_related('resident').all()
    if q:
        complaints = complaints.filter(Q(title__icontains=q) | Q(resident__username__icontains=q))
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    return render(request, 'admin/complaints.html', {
        'complaints': complaints, 'q': q, 'status_filter': status_filter
    })


@admin_required
def admin_update_complaint(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    form = ComplaintUpdateForm(request.POST or None, instance=complaint)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Complaint status updated.')
        return redirect('admin_complaints')
    return render(request, 'admin/complaint_update.html', {'form': form, 'complaint': complaint})


@admin_required
def admin_delete_complaint(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    if request.method == 'POST':
        complaint.delete()
        messages.success(request, 'Complaint deleted.')
        return redirect('admin_complaints')
    return render(request, 'admin/confirm_delete.html', {'obj': complaint, 'type': 'Complaint'})


# ── NOTICES MANAGEMENT ──
@admin_required
def admin_notices(request):
    notices = Notice.objects.select_related('created_by').all()
    return render(request, 'admin/notices.html', {'notices': notices})


@admin_required
def admin_add_notice(request):
    form = NoticeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        notice = form.save(commit=False)
        notice.created_by = request.user
        notice.save()
        messages.success(request, 'Notice posted.')
        return redirect('admin_notices')
    return render(request, 'admin/notice_form.html', {'form': form, 'action': 'Post'})


@admin_required
def admin_edit_notice(request, pk):
    notice = get_object_or_404(Notice, pk=pk)
    form = NoticeForm(request.POST or None, instance=notice)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Notice updated.')
        return redirect('admin_notices')
    return render(request, 'admin/notice_form.html', {'form': form, 'action': 'Edit', 'obj': notice})


@admin_required
def admin_delete_notice(request, pk):
    notice = get_object_or_404(Notice, pk=pk)
    if request.method == 'POST':
        notice.delete()
        messages.success(request, 'Notice deleted.')
        return redirect('admin_notices')
    return render(request, 'admin/confirm_delete.html', {'obj': notice, 'type': 'Notice'})


# ── SECURITY STAFF MANAGEMENT ──
@admin_required
def admin_security_staff(request):
    staff = User.objects.filter(role='security')
    return render(request, 'admin/security_staff.html', {'staff': staff})


# ── VISITOR LOGS (Admin view) ──
@admin_required
def admin_visitors(request):
    visitors = Visitor.objects.select_related('security_guard').all()
    return render(request, 'admin/visitors.html', {'visitors': visitors})


# ═══════════════════════════════════════════════
# RESIDENT VIEWS
# ═══════════════════════════════════════════════

@resident_required
def resident_dashboard(request):
    """Resident's personal dashboard."""
    user = request.user
    my_complaints   = Complaint.objects.filter(resident=user).order_by('-created_at')[:5]
    my_maintenance  = Maintenance.objects.filter(resident=user).order_by('-year', 'month')[:6]
    latest_notices  = Notice.objects.order_by('-created_at')[:4]
    my_visitors     = Visitor.objects.filter(flat=user.flat).order_by('-entry_time')[:5] if user.flat else []
    pending_payment = Maintenance.objects.filter(resident=user, status='pending').first()

    context = {
        'my_complaints': my_complaints,
        'my_maintenance': my_maintenance,
        'latest_notices': latest_notices,
        'my_visitors': my_visitors,
        'pending_payment': pending_payment,
        'open_count': Complaint.objects.filter(resident=user, status='open').count(),
        'resolved_count': Complaint.objects.filter(resident=user, status='resolved').count(),
    }
    return render(request, 'resident/dashboard.html', context)


@resident_required
def resident_submit_complaint(request):
    form = ComplaintForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        complaint = form.save(commit=False)
        complaint.resident = request.user
        complaint.flat = request.user.flat or ''
        complaint.save()
        messages.success(request, 'Complaint submitted successfully!')
        return redirect('resident_complaints')
    return render(request, 'resident/submit_complaint.html', {'form': form})


@resident_required
def resident_complaints(request):
    complaints = Complaint.objects.filter(resident=request.user).order_by('-created_at')
    return render(request, 'resident/complaints.html', {'complaints': complaints})


@resident_required
def resident_maintenance(request):
    records = Maintenance.objects.filter(resident=request.user).order_by('-year', 'month')
    total_paid = records.filter(status='paid').aggregate(t=Sum('amount'))['t'] or 0
    total_pending = records.filter(status='pending').aggregate(t=Sum('amount'))['t'] or 0
    return render(request, 'resident/maintenance.html', {
        'records': records,
        'total_paid': total_paid,
        'total_pending': total_pending,
    })


@resident_required
def resident_notices(request):
    notices = Notice.objects.order_by('-created_at')
    return render(request, 'resident/notices.html', {'notices': notices})


@resident_required
def resident_visitors(request):
    user = request.user
    visitors = Visitor.objects.filter(flat=user.flat).order_by('-entry_time') if user.flat else []
    return render(request, 'resident/visitors.html', {'visitors': visitors})


@login_required
def profile(request):
    form = ProfileUpdateForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated.')
        return redirect('profile')
    return render(request, 'profile.html', {'form': form})


# ═══════════════════════════════════════════════
# SECURITY VIEWS
# ═══════════════════════════════════════════════

@security_required
def security_dashboard(request):
    """Security guard dashboard."""
    today = timezone.now().date()
    today_visitors  = Visitor.objects.filter(entry_time__date=today)
    inside_visitors = Visitor.objects.filter(status='inside')
    all_visitors    = Visitor.objects.order_by('-entry_time')[:20]

    context = {
        'today_count':  today_visitors.count(),
        'inside_count': inside_visitors.count(),
        'inside_visitors': inside_visitors,
        'recent_visitors': all_visitors,
    }
    return render(request, 'security/dashboard.html', context)


@security_required
def security_add_visitor(request):
    form = VisitorForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        visitor = form.save(commit=False)
        visitor.security_guard = request.user
        visitor.entry_time = timezone.now()
        visitor.status = 'inside'
        visitor.save()
        messages.success(request, f'Entry registered for {visitor.name}!')
        return redirect('security_dashboard')
    return render(request, 'security/add_visitor.html', {'form': form})


@security_required
def security_visitors(request):
    q = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    visitors = Visitor.objects.select_related('security_guard').all()
    if q:
        visitors = visitors.filter(Q(name__icontains=q) | Q(flat__icontains=q) | Q(phone__icontains=q))
    if status_filter:
        visitors = visitors.filter(status=status_filter)
    return render(request, 'security/visitors.html', {
        'visitors': visitors, 'q': q, 'status_filter': status_filter
    })


@security_required
def security_mark_exit(request, pk):
    """Record visitor exit time."""
    visitor = get_object_or_404(Visitor, pk=pk)
    visitor.exit_time = timezone.now()
    visitor.status = 'exited'
    visitor.save()
    messages.success(request, f'{visitor.name} exit recorded.')
    return redirect('security_dashboard')


# ═══════════════════════════════════════════════
# API / AJAX
# ═══════════════════════════════════════════════

@login_required
def chart_data(request):
    """API endpoint for dashboard charts."""
    months = ['January','February','March','April','May','June',
              'July','August','September','October','November','December']
    data = []
    for m in months:
        total = Maintenance.objects.filter(status='paid', month=m, year=2025).aggregate(s=Sum('amount'))['s'] or 0
        data.append(float(total))
    return JsonResponse({'labels': months, 'data': data})
