from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User

class PhoneBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        phone = kwargs.get('phone') or username
        try:
            user = User.objects.get(profile__phone=phone)
        except User.DoesNotExist:
            return None

        if user.check_password(password):
            return user
        return None
