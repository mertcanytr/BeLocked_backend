from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from django.contrib.auth.models import User
from rest_framework import viewsets
from .views import (
    GroupViewSet, PhotoViewSet, CommentViewSet,
    InvitationViewSet, NotificationViewSet,
    phone_login, signup
)
from . import views
from .serializers import UserSerializer, FriendSerializer

# 👤 Kullanıcıları listelemek için
class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

# 👥 Arkadaşları listelemek için
class FriendViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = FriendSerializer


# Router
router = DefaultRouter()
router.register(r'groups', GroupViewSet, basename='group')
router.register(r'photos', PhotoViewSet, basename='photo')
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'invitations', InvitationViewSet, basename='invitation')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'users', UserViewSet, basename='user')
router.register(r'friends', FriendViewSet, basename='friend')

urlpatterns = [
    path('', views.api_overview, name='api-overview'),
    path('test/', views.test_api, name='test-api'),
    path('auth/token/', obtain_auth_token, name='api_token_auth'),

    # 🔑 Auth endpointleri
    path("auth/login/", phone_login, name="phone-login"),
    path("auth/signup/", signup, name="signup"),

    path('api/', include(router.urls)),
]
