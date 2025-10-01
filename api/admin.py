# api/admin.py
from django.contrib import admin
from .models import *


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'is_phone_verified', 'created_at']
    list_filter = ['is_phone_verified', 'created_at']


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'photo_start_range', 'photo_end_range', 'photo_window_duration', 'is_active')
    list_filter = ('is_active', 'photo_start_range', 'photo_end_range')


@admin.register(PhotoSession)
class PhotoSessionAdmin(admin.ModelAdmin):
    list_display = ['group', 'date', 'start_time', 'end_time', 'is_active']
    list_filter = ['date', 'is_active']


@admin.register(GroupMembership)
class GroupMembershipAdmin(admin.ModelAdmin):
    list_display = ['user', 'group', 'is_admin', 'joined_at']
    list_filter = ['is_admin', 'joined_at']


@admin.register(GroupInvitation)
class GroupInvitationAdmin(admin.ModelAdmin):
    list_display = ['group', 'inviter', 'invitee', 'status', 'created_at']
    list_filter = ['status', 'created_at']


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ['user', 'group', 'session', 'caption', 'created_at']
    list_filter = ['group', 'session']


@admin.register(PhotoReaction)
class PhotoReactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'photo', 'reaction', 'created_at']
    list_filter = ['reaction']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'photo', 'content', 'created_at']
    list_filter = ['created_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'type', 'title', 'is_read', 'created_at']
    list_filter = ['type', 'is_read']
