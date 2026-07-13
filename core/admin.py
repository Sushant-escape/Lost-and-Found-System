from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User, Admin, LostItem, FoundItem, MatchEngine, AdminReport


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        ('Lost & Found profile', {'fields': ('full_name', 'phone', 'role')}),
    )
    list_display = ['username', 'full_name', 'email', 'role', 'is_staff']


@admin.register(Admin)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'employee_id']


@admin.register(LostItem)
class LostItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'color', 'date_lost', 'location', 'status', 'reported_by']
    list_filter = ['status']
    search_fields = ['name', 'description', 'location']


@admin.register(FoundItem)
class FoundItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'color', 'date_found', 'location', 'status', 'placed_by']
    list_filter = ['status']
    search_fields = ['name', 'description', 'location']


@admin.register(MatchEngine)
class MatchEngineAdmin(admin.ModelAdmin):
    list_display = ['lost_item', 'found_item', 'match_score', 'verified']
    list_filter = ['verified']


@admin.register(AdminReport)
class AdminReportAdmin(admin.ModelAdmin):
    list_display = ['admin', 'generated_at']
