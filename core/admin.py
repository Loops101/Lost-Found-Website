# core/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, Category, Item, Message, Claim, Match,
    Comment, Testimonial, Notification, Report,
    IDDocumentDetail  # ← THIS WAS MISSING!
)

# ────────────────────────────── USER ──────────────────────────────
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'is_verified', 'items_posted', 'date_joined']
    list_filter = ['role', 'is_verified', 'is_staff', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone_number']
    ordering = ['-date_joined']
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone_number', 'address', 'avatar')}),
        ('Permissions', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'is_verified', 'groups', 'user_permissions')}),
        ('Statistics', {'fields': ('items_posted', 'items_claimed', 'items_returned')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'role'),
        }),
    )

# ────────────────────────────── CATEGORY ──────────────────────────────
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'items_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']

# ────────────────────────────── ITEM ──────────────────────────────
@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['ticket_number', 'name', 'category', 'report_type', 'status', 'location', 'reporter', 'report_date', 'views_count', 'contact_method']
    list_filter = ['status', 'report_type', 'category', 'report_date', 'is_active', 'contact_method']
    search_fields = ['ticket_number', 'name', 'description', 'location', 'brand', 'full_name_initial']
    date_hierarchy = 'report_date'
    ordering = ['-report_date']
    readonly_fields = ['ticket_number', 'report_date', 'updated_at', 'views_count']

    fieldsets = (
        ('Basic Info', {'fields': ('ticket_number', 'name', 'description', 'category', 'report_type', 'status', 'contact_method')}),
        ('Details', {'fields': ('color', 'brand', 'size', 'special_marks', 'model_number', 'serial_number')}),
        ('ID Document (Public View)', {'fields': ('document_type', 'full_name_initial', 'id_number_last4')}),
        ('Images', {'fields': ('image1', 'image2', 'image3')}),
        ('Location & Date', {'fields': ('location', 'date_lost_found')}),
        ('Relations', {'fields': ('reporter', 'claimer')}),
        ('Metadata', {'fields': ('report_date', 'updated_at', 'views_count', 'is_active')}),
    )

    actions = ['mark_as_returned', 'mark_as_claimed']

    def mark_as_returned(self, request, queryset):
        updated = queryset.update(status='returned')
        self.message_user(request, f'{updated} items marked as returned.')
    mark_as_returned.short_description = "Mark selected as returned"

    def mark_as_claimed(self, request, queryset):
        updated = queryset.update(status='claimed')
        self.message_user(request, f'{updated} items marked as claimed.')
    mark_as_claimed.short_description = "Mark selected as claimed"


# ────────────────────────────── ID DOCUMENT DETAIL (SECRET!) ──────────────────────────────
@admin.register(IDDocumentDetail)
class IDDocumentDetailAdmin(admin.ModelAdmin):
    list_display = ['item', 'full_name', 'full_id_number', 'date_of_birth', 'id_number_last4']
    search_fields = ['item__ticket_number', 'full_name', 'full_id_number']
    readonly_fields = ['item', 'full_name', 'full_id_number', 'date_of_birth', 'first_initial', 'last_initial', 'id_number_last4']

    def has_add_permission(self, request):
        return False  # Only created automatically via OCR

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser  # Only superuser can edit full data


# ────────────────────────────── REST OF MODELS (unchanged) ──────────────────────────────
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'receiver', 'item', 'timestamp', 'is_read']
    list_filter = ['is_read', 'timestamp']
    search_fields = ['sender__username', 'receiver__username', 'content']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']

@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ['item', 'claimer', 'status', 'claim_date']
    list_filter = ['status', 'claim_date']
    search_fields = ['item__ticket_number', 'claimer__username']
    date_hierarchy = 'claim_date'
    ordering = ['-claim_date']

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ['lost_item', 'found_item', 'match_score', 'status', 'created_at']
    list_filter = ['status', 'match_score']
    ordering = ['-match_score']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'item', 'content_preview', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__username', 'content']
    ordering = ['-created_at']

    def content_preview(self, obj):
        return (obj.content[:50] + '...') if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'

@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ['user', 'rating', 'text_preview', 'status', 'created_at']
    list_filter = ['status', 'rating']
    search_fields = ['user__username', 'text']

    def text_preview(self, obj):
        return (obj.text[:60] + '...') if len(obj.text) > 60 else obj.text

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'notification_type', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read']
    ordering = ['-created_at']

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['reporter', 'reason', 'status', 'item', 'created_at']
    list_filter = ['status', 'reason']
    ordering = ['-created_at']