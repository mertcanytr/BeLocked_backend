# api/utils.py
import random
from datetime import datetime, timedelta
from django.utils import timezone
from .models import PhotoSession, Notification



def get_random_time_between(start, end, date):
    """
    İki saat arasında random bir zaman döndürür.
    start ve end: datetime.time
    date: datetime.date
    """
    start_dt = datetime.combine(date, start)
    end_dt = datetime.combine(date, end)

    # timezone aware yapalım
    start_dt = timezone.make_aware(start_dt)
    end_dt = timezone.make_aware(end_dt)

    total_seconds = int((end_dt - start_dt).total_seconds())
    rand_seconds = random.randint(0, total_seconds)
    return start_dt + timedelta(seconds=rand_seconds)


def get_or_create_today_session(group):
    """Grup için bugünün fotoğraf session'unu getir veya oluştur"""
    today = timezone.localdate()

    # start ve end için group.photo_start_range ile group.photo_end_range arasından random saat seç
    start_range = datetime.combine(today, group.photo_start_range)
    end_range = datetime.combine(today, group.photo_end_range)

    # timezone aware yap
    start_range = timezone.make_aware(start_range)
    end_range = timezone.make_aware(end_range)

    # aralıktan random dakika seç
    delta_minutes = int((end_range - start_range).total_seconds() / 60)
    random_minute = random.randint(0, delta_minutes)

    start_time = start_range + timedelta(minutes=random_minute)
    end_time = start_time + timedelta(minutes=group.photo_window_duration)

    # Önceden hesaplanan değerleri defaults içinde veriyoruz
    session, created = PhotoSession.objects.get_or_create(
        group=group,
        date=today,
        defaults={
            "start_time": start_time,
            "end_time": end_time,
            "is_active": True,
        },
    )

    return session

def send_notification(user, type, title, message, related_group=None, related_photo=None):
    """
    Basit bildirim oluşturma fonksiyonu.
    """
    return Notification.objects.create(
        user=user,
        type=type,
        title=title,
        message=message,
        related_group=related_group,
        related_photo=related_photo
    )