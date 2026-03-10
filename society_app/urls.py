"""
SAGAR NITESH AUTOMATIONS — URL Patterns
"""

from django.urls import path
from . import views

urlpatterns = [
    # ── PUBLIC ──
    path('',            views.home,          name='home'),
    path('login/',      views.user_login,    name='login'),
    path('register/',   views.user_register, name='register'),
    path('logout/',     views.user_logout,   name='logout'),
    path('dashboard/',  views.dashboard,     name='dashboard'),
    path('profile/',    views.profile,       name='profile'),
    path('api/chart/',  views.chart_data,    name='chart_data'),

    # ── ADMIN ──
    path('admin-panel/',                              views.admin_dashboard,        name='admin_dashboard'),
    path('admin-panel/residents/',                    views.admin_residents,        name='admin_residents'),
    path('admin-panel/residents/add/',                views.admin_add_resident,     name='admin_add_resident'),
    path('admin-panel/residents/<int:pk>/edit/',      views.admin_edit_resident,    name='admin_edit_resident'),
    path('admin-panel/residents/<int:pk>/delete/',    views.admin_delete_resident,  name='admin_delete_resident'),
    path('admin-panel/flats/',                        views.admin_flats,            name='admin_flats'),
    path('admin-panel/flats/add/',                    views.admin_add_flat,         name='admin_add_flat'),
    path('admin-panel/flats/<int:pk>/edit/',          views.admin_edit_flat,        name='admin_edit_flat'),
    path('admin-panel/flats/<int:pk>/delete/',        views.admin_delete_flat,      name='admin_delete_flat'),
    path('admin-panel/maintenance/',                  views.admin_maintenance,      name='admin_maintenance'),
    path('admin-panel/maintenance/add/',              views.admin_add_maintenance,  name='admin_add_maintenance'),
    path('admin-panel/maintenance/<int:pk>/edit/',    views.admin_edit_maintenance, name='admin_edit_maintenance'),
    path('admin-panel/maintenance/<int:pk>/paid/',    views.admin_mark_paid,        name='admin_mark_paid'),
    path('admin-panel/maintenance/<int:pk>/delete/',  views.admin_delete_maintenance,name='admin_delete_maintenance'),
    path('admin-panel/complaints/',                   views.admin_complaints,       name='admin_complaints'),
    path('admin-panel/complaints/<int:pk>/update/',   views.admin_update_complaint, name='admin_update_complaint'),
    path('admin-panel/complaints/<int:pk>/delete/',   views.admin_delete_complaint, name='admin_delete_complaint'),
    path('admin-panel/notices/',                      views.admin_notices,          name='admin_notices'),
    path('admin-panel/notices/add/',                  views.admin_add_notice,       name='admin_add_notice'),
    path('admin-panel/notices/<int:pk>/edit/',        views.admin_edit_notice,      name='admin_edit_notice'),
    path('admin-panel/notices/<int:pk>/delete/',      views.admin_delete_notice,    name='admin_delete_notice'),
    path('admin-panel/security-staff/',               views.admin_security_staff,   name='admin_security_staff'),
    path('admin-panel/visitors/',                     views.admin_visitors,         name='admin_visitors'),

    # ── RESIDENT ──
    path('resident/',             views.resident_dashboard,        name='resident_dashboard'),
    path('resident/complaint/',   views.resident_submit_complaint, name='resident_submit_complaint'),
    path('resident/complaints/',  views.resident_complaints,       name='resident_complaints'),
    path('resident/maintenance/', views.resident_maintenance,      name='resident_maintenance'),
    path('resident/notices/',     views.resident_notices,          name='resident_notices'),
    path('resident/visitors/',    views.resident_visitors,         name='resident_visitors'),

    # ── SECURITY ──
    path('security/',                         views.security_dashboard,   name='security_dashboard'),
    path('security/add-visitor/',             views.security_add_visitor, name='security_add_visitor'),
    path('security/visitors/',                views.security_visitors,    name='security_visitors'),
    path('security/exit/<int:pk>/',           views.security_mark_exit,   name='security_mark_exit'),
]
