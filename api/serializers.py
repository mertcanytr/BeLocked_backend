from rest_framework import serializers
from django.contrib.auth.models import User
from .models import *
from django.utils import timezone
from django.conf import settings


# 👤 Kullanıcı
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']


# Arkadaş listesi için daha sade serializer
class FriendSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']


# 👥 Grup
class GroupSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)
    members_count = serializers.SerializerMethodField()
    is_photo_time_active = serializers.SerializerMethodField()
    next_photo_time = serializers.SerializerMethodField()
    members = serializers.SerializerMethodField()  # ✅ eklendi

    class Meta:
        model = Group
        fields = [
            'id', 'name', 'creator',
            'photo_start_range', 'photo_end_range', 'photo_window_duration',
            'members_count', 'is_photo_time_active', 'next_photo_time',
            'created_at', 'members'   # ✅ members alanı eklendi
        ]

    def get_members_count(self, obj):
        return obj.members.count()

    def get_is_photo_time_active(self, obj):
        return obj.is_photo_time_active()

    def get_next_photo_time(self, obj):
        return obj.next_photo_time()

    def get_members(self, obj):
        memberships = GroupMembership.objects.filter(group=obj).select_related("user")
        return [{'id': m.user.id, 'username': m.user.username, 'is_admin': m.is_admin} for m in memberships]


class GroupCreateSerializer(serializers.ModelSerializer):
    member_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)

    class Meta:
        model = Group
        fields = [
            'id', 'name',
            'photo_start_range', 'photo_end_range', 'photo_window_duration',
            'member_ids'
        ]

    def create(self, validated_data):
        request = self.context['request']
        member_ids = validated_data.pop('member_ids', [])
        group = Group.objects.create(creator=request.user, **validated_data)

        # creator admin olarak eklensin
        GroupMembership.objects.create(user=request.user, group=group, is_admin=True)

        # diğer üyeler
        users = User.objects.filter(id__in=member_ids).exclude(id=request.user.id)
        GroupMembership.objects.bulk_create([GroupMembership(user=u, group=group) for u in users])

        return group


class PhotoSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    reactions_count = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()
    user_reaction = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Photo
        fields = [
            'id', 'user', 'image', 'image_url', 'caption', 'location_name',
            'reactions_count', 'comments_count', 'user_reaction', 'created_at'
        ]

    def get_reactions_count(self, obj):
        return obj.reactions.count()

    def get_comments_count(self, obj):
        return obj.comments.count()

    def get_user_reaction(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            reaction = obj.reactions.filter(user=request.user).first()
            return reaction.reaction if reaction else None
        return None

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None


class PhotoSessionSerializer(serializers.ModelSerializer):
    start_time_local = serializers.SerializerMethodField()
    end_time_local = serializers.SerializerMethodField()

    class Meta:
        model = PhotoSession
        fields = ['id', 'group', 'date', 'start_time', 'end_time', 'is_active',
                  'start_time_local', 'end_time_local']

    def get_start_time_local(self, obj):
        return timezone.localtime(obj.start_time).strftime("%Y-%m-%d %H:%M:%S")

    def get_end_time_local(self, obj):
        return timezone.localtime(obj.end_time).strftime("%Y-%m-%d %H:%M:%S")


class PhotoUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Photo
        fields = ['id', 'image', 'caption', 'latitude', 'longitude', 'location_name']

    def validate(self, attrs):
        request = self.context['request']
        group = self.context['group']
        session = self.context.get('session')

        # TEST MODE bypass
        if getattr(settings, "TEST_MODE", False):
            return attrs

        if not session or not session.is_session_active():
            raise serializers.ValidationError("Şu an bu grup için fotoğraf penceresi aktif değil.")

        if Photo.objects.filter(user=request.user, group=group, session=session).exists():
            raise serializers.ValidationError("Bu seans için zaten fotoğraf gönderdiniz.")
        return attrs

    def create(self, validated_data):
        request = self.context['request']
        group = self.context['group']
        session = self.context['session']
        return Photo.objects.create(user=request.user, group=group, session=session, **validated_data)


class CommentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'user', 'content', 'created_at']


class ReactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PhotoReaction
        fields = ['reaction']

    def create(self, validated_data):
        request = self.context['request']
        photo = self.context['photo']
        obj, _ = PhotoReaction.objects.update_or_create(
            user=request.user, photo=photo, defaults={'reaction': validated_data['reaction']}
        )
        return obj


class InvitationSerializer(serializers.ModelSerializer):
    inviter = UserSerializer(read_only=True)
    invitee = UserSerializer(read_only=True)

    class Meta:
        model = GroupInvitation
        fields = ['id', 'group', 'inviter', 'invitee', 'status', 'created_at']


class NotificationSerializer(serializers.ModelSerializer):
    related_group_name = serializers.CharField(source="related_group.name", read_only=True)
    related_photo_id = serializers.UUIDField(source="related_photo.id", read_only=True)

    class Meta:
        model = Notification
        fields = [
            "id",
            "type",
            "title",
            "message",
            "related_group",
            "related_group_name",
            "related_photo",
            "related_photo_id",
            "is_read",
            "created_at",
        ]

# 👥 Arkadaşlık için (basit user serializer)
class FriendSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']