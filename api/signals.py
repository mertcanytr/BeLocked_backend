from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import UserProfile

# @receiver(post_save, sender=User)
# def create_profile(sender, instance, created, **kwargs):
#     if created:
#         # Zaten profil varsa tekrar oluşturma
#         if not hasattr(instance, "profile"):
#             try:
#                 UserProfile.objects.create(user=instance)
#             except Exception as e:
#                 print(">>> UserProfile oluşturulurken hata:", str(e))