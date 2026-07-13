from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from ..models import Admin, AdminReport, LostItem, FoundItem, MatchEngine


def _is_admin(user):
    return user.is_authenticated and (user.is_admin_role() or user.is_superuser)


def _get_or_create_admin_profile(user):
    profile, _created = Admin.objects.get_or_create(
        user=user,
        defaults={'employee_id': f"EMP-{user.pk:04d}"},
    )
    return profile


@user_passes_test(_is_admin, login_url='login')
def admin_dashboard_view(request):
    """Admin.manageReport() + AdminReport.generateCharts()"""
    admin_profile = _get_or_create_admin_profile(request.user)

    report_data = admin_profile.manage_report()

    admin_report = AdminReport.objects.create(admin=admin_profile)
    stats = admin_report.generate_charts()

    pending_matches = MatchEngine.objects.filter(verified=False).select_related(
        'lost_item', 'found_item'
    )

    return render(request, 'core/admin_dashboard.html', {
        'lost_items': report_data['lost_items'],
        'found_items': report_data['found_items'],
        'stats': stats,
        'pending_matches': pending_matches,
    })


@user_passes_test(_is_admin, login_url='login')
def admin_update_status_view(request, kind, pk):
    """Admin.updateItemStatus()"""
    admin_profile = _get_or_create_admin_profile(request.user)

    if kind == 'lost':
        item = get_object_or_404(LostItem, pk=pk)
        choices = LostItem.STATUS_CHOICES
    else:
        item = get_object_or_404(FoundItem, pk=pk)
        choices = FoundItem.STATUS_CHOICES

    if request.method == 'POST':
        new_status = request.POST.get('status')
        valid_values = [c[0] for c in choices]
        if new_status in valid_values:
            admin_profile.update_item_status(item, new_status)
            messages.success(request, f"Status updated to '{new_status}'.")

    return redirect('admin_dashboard')


@user_passes_test(_is_admin, login_url='login')
def admin_verify_claim_view(request, pk):
    """Admin.verifyClaim()"""
    admin_profile = _get_or_create_admin_profile(request.user)
    match = get_object_or_404(MatchEngine, pk=pk)

    admin_profile.verify_claim(match)
    messages.success(
        request,
        f"Claim verified: '{match.lost_item.name}' matched with '{match.found_item.name}'."
    )
    return redirect('admin_dashboard')
