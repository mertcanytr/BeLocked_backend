# api/models.py
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import datetime, timedelta
import uuid

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, unique=True)
    profile_image = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    is_phone_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"

class Group(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_groups')
    members = models.ManyToManyField(User, through='GroupMembership', related_name='locket_groups')
    
    # Artık sabit saat yerine zaman aralığı
    photo_start_range = models.TimeField(help_text="Fotoğraf penceresi başlangıcı (örn: 13:00)")
    photo_end_range = models.TimeField(help_text="Fotoğraf penceresi bitişi (örn: 14:00)")
    photo_window_duration = models.IntegerField(default=3, help_text="Fotoğraf penceresi süresi (dakika)")
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def is_photo_time_active(self):
        """Eğer bir aktif session varsa True döner"""
        now = timezone.now()
        active_session = self.photo_sessions.filter(start_time__lte=now, end_time__gte=now, is_active=True).first()
        return active_session is not None

    def next_photo_time(self):
        """Bir sonraki session'ın başlangıç zamanı (eğer oluşturulmuşsa)"""
        next_session = self.photo_sessions.filter(start_time__gte=timezone.now()).order_by('start_time').first()
        return next_session.start_time if next_session else None

class GroupMembership(models.Model):
    """Grup üyelik bilgileri"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)
    is_admin = models.BooleanField(default=False)  # Grup yöneticisi mi
    
    class Meta:
        unique_together = ('user', 'group')

class PhotoSession(models.Model):
    """Her günün fotoğraf sesyonu"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='photo_sessions')
    date = models.DateField()
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('group', 'date')

    def __str__(self):
        return f"{self.group.name} - {self.date}"

    def is_session_active(self):
        """Sesyon aktif mi kontrol eder"""
        now = timezone.now()
        return self.start_time <= now <= self.end_time and self.is_active

class Photo(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='photos')
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='photos')
    session = models.ForeignKey(PhotoSession, on_delete=models.CASCADE, related_name='photos')
    
    # Fotoğraf dosyası
    image = models.ImageField(upload_to='group_photos/')
    
    # Fotoğraf meta verileri
    caption = models.TextField(max_length=500, blank=True)
    
    # Lokasyon bilgileri (opsiyonel)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    location_name = models.CharField(max_length=200, blank=True)
    
    # Kamera bilgileri - gerçek kameradan çekildiğini doğrulamak için
    is_camera_photo = models.BooleanField(default=True)
    device_info = models.JSONField(blank=True, null=True)  # Cihaz bilgileri
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Her kullanıcı her sesyonda sadece bir fotoğraf atabilir
        unique_together = ('user', 'session')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.group.name} - {self.session.date}"

    def clean(self):
        pass

class PhotoReaction(models.Model):
    """Fotoğraflara tepki (emoji reactions)"""
    REACTION_CHOICES = [
        ('❤️', 'Heart'),
        ('😂', 'Laugh'),
        ('😮', 'Wow'),
        ('😢', 'Sad'),
        ('👍', 'Like'),
        ('🔥', 'Fire'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    photo = models.ForeignKey(Photo, on_delete=models.CASCADE, related_name='reactions')
    reaction = models.CharField(max_length=10, choices=REACTION_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'photo')  # Her kullanıcı her fotoğrafa sadece bir tepki verebilir

class Comment(models.Model):
    """Fotoğraflara yorum"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    photo = models.ForeignKey(Photo, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.user.username}: {self.content[:50]}"

class Notification(models.Model):
    """Bildirim sistemi"""
    NOTIFICATION_TYPES = [
        ('photo_time', 'Fotoğraf Zamanı'),
        ('new_photo', 'Yeni Fotoğraf'),
        ('group_invite', 'Grup Daveti'),
        ('reaction', 'Tepki'),
        ('comment', 'Yorum'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=100)
    message = models.TextField(max_length=300)
    related_group = models.ForeignKey(Group, on_delete=models.CASCADE, null=True, blank=True)
    related_photo = models.ForeignKey(Photo, on_delete=models.CASCADE, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

class GroupInvitation(models.Model):
    """Grup davetleri"""
    STATUS_CHOICES = [
        ('pending', 'Beklemede'),
        ('accepted', 'Kabul Edildi'),
        ('declined', 'Reddedildi'),
    ]
    
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='invitations')
    inviter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_invitations')
    invitee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_invitations')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('group', 'invitee')

    def __str__(self):
        return f"{self.inviter.username} -> {self.invitee.username} ({self.group.name})"