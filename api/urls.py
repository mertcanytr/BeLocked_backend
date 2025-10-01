from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views import *
from . import views
from api.views import NotificationViewSet
from .views import phone_login, signup

router = DefaultRouter()
router.register(r'groups', GroupViewSet, basename='group')
router.register(r'photos', PhotoViewSet, basename='photo')
router.register(r'comments', CommentViewSet, basename='comment')
router.register(r'invitations', InvitationViewSet, basename='invitation')
router.register(r'notifications', NotificationViewSet, basename='notifications')

urlpatterns = [
    path('', views.api_overview, name='api-overview'),
    path('test/', views.test_api, name='test-api'),
    path('auth/token/', obtain_auth_token, name='api_token_auth'),
    path("login/", phone_login, name="phone-login"),
    path("signup/", signup, name="signup"),   # artık import edildi
    path('api/', include(router.urls)),
]