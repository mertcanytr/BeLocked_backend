from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from django.utils import timezone
from .models import *
from .serializers import *
from .permissions import IsGroupMember, IsGroupAdmin, IsOwnerOrReadOnly
from .utils import get_or_create_today_session
from django.http import JsonResponse
from rest_framework.authtoken.models import Token
from django.db import IntegrityError, transaction


def test_view(request):
    return JsonResponse({'message': 'API çalışıyor!'})


@api_view(['GET'])
@permission_classes([AllowAny])
def api_overview(request):
    api_urls = {
        'message': 'Locket API çalışıyor!',
        'endpoints': {
            'Test': 'GET /api/test/',
            'Admin': 'http://localhost:8000/admin/',
            'Groups': '/api/groups/',
            'Friends': '/api/friends/',
            'Invitations': '/api/invitations/',
        }
    }
    return Response(api_urls)


@api_view(['GET'])
@permission_classes([AllowAny])
def test_api(request):
    return Response({
        'message': 'Database bağlantısı başarılı!',
        'database_stats': {
            'users_count': User.objects.count(),
            'groups_count': Group.objects.count(),
            'photos_count': Photo.objects.count(),
            'sessions_count': PhotoSession.objects.count(),
        },
        'models_loaded': [
            'UserProfile', 'Group', 'GroupMembership',
            'PhotoSession', 'Photo', 'PhotoReaction',
            'Comment', 'Notification', 'GroupInvitation'
        ]
    })
    

# ✅ GRUPLAR
class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all().select_related('creator')
    serializer_class = GroupSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # sadece üyesi olunan gruplar
        return Group.objects.filter(groupmembership__user=self.request.user).distinct()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return GroupCreateSerializer
        return GroupSerializer

    def perform_create(self, serializer):
        # grup oluşturulunca creator otomatik ekleniyor
        group = serializer.save(creator=self.request.user)
        GroupMembership.objects.get_or_create(group=group, user=self.request.user, defaults={"is_admin": True})

    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated, IsGroupMember])
    def members(self, request, pk=None):
        group = self.get_object()
        qs = GroupMembership.objects.filter(group=group).select_related('user')
        data = [{'id': m.user.id, 'username': m.user.username, 'is_admin': m.is_admin} for m in qs]
        return Response(data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsGroupAdmin])
    def invite(self, request, pk=None):
        group = self.get_object()
        user_id = request.data.get('user_id')
        invitee = get_object_or_404(User, id=user_id)
        inv, created = GroupInvitation.objects.get_or_create(
            group=group, inviter=request.user, invitee=invitee
        )
        return Response({'status': inv.status})

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsGroupMember])
    def leave(self, request, pk=None):
        group = self.get_object()
        GroupMembership.objects.filter(group=group, user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated, IsGroupMember])
    def today_session(self, request, pk=None):
        group = self.get_object()
        session = get_or_create_today_session(group)
        return Response(PhotoSessionSerializer(session).data)


# ✅ DAVETLER
class InvitationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InvitationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return GroupInvitation.objects.filter(invitee=self.request.user).select_related('group', 'inviter', 'invitee')

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def respond(self, request, pk=None):
        inv = self.get_object()
        action_ = request.data.get('action')
        if inv.invitee != request.user or inv.status != 'pending':
            return Response(status=403)
        if action_ == 'accept':
            GroupMembership.objects.get_or_create(user=request.user, group=inv.group)
            inv.status = 'accepted'
        else:
            inv.status = 'declined'
        inv.responded_at = timezone.now()
        inv.save(update_fields=['status', 'responded_at'])
        return Response({'status': inv.status})


# ✅ YENİ: Arkadaş endpointi
class FriendViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # basit: tüm kullanıcıları getir (kendini çıkar)
        return User.objects.exclude(id=self.request.user.id)


# ✅ Kullanıcıları görmek için (opsiyonel)
class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
def test_view(request):
    return JsonResponse({'message': 'API çalışıyor!'})

@api_view(['GET'])
@permission_classes([AllowAny])
def api_overview(request):
    api_urls = {
        'message': 'Locket API çalışıyor!',
        'endpoints': {
            'Test': 'GET /api/test/',
            'Admin': 'http://localhost:8000/admin/',
        }
    }
    return Response(api_urls)

@api_view(['GET'])
@permission_classes([AllowAny])
def test_api(request):
    return Response({
        'message': 'Database bağlantısı başarılı!',
        'database_stats': {
            'users_count': User.objects.count(),
            'groups_count': Group.objects.count(),
            'photos_count': Photo.objects.count(),
            'sessions_count': PhotoSession.objects.count(),
        },
        'models_loaded': [
            'UserProfile', 'Group', 'GroupMembership', 
            'PhotoSession', 'Photo', 'PhotoReaction',
            'Comment', 'Notification', 'GroupInvitation'
        ]
    })
    


class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all().select_related('creator')
    serializer_class = GroupSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # sadece üyesi olunan gruplar
        return Group.objects.filter(groupmembership__user=self.request.user).distinct()

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return GroupCreateSerializer
        return GroupSerializer

    def perform_create(self, serializer):
        serializer.save()  # creator ve üyeler serializer içinde hallediliyor

    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated, IsGroupMember])
    def members(self, request, pk=None):
        group = self.get_object()
        qs = GroupMembership.objects.filter(group=group).select_related('user')
        data = [{'id': m.user.id, 'username': m.user.username, 'is_admin': m.is_admin} for m in qs]
        return Response(data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsGroupAdmin])
    def invite(self, request, pk=None):
        group = self.get_object()
        user_id = request.data.get('user_id')
        invitee = get_object_or_404(User, id=user_id)
        inv, created = GroupInvitation.objects.get_or_create(
            group=group, inviter=request.user, invitee=invitee
        )
        return Response({'status': inv.status})

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated, IsGroupMember])
    def leave(self, request, pk=None):
        group = self.get_object()
        GroupMembership.objects.filter(group=group, user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated, IsGroupMember])
    def today_session(self, request, pk=None):
        group = self.get_object()
        print(">>> DEBUG: today_session çağrıldı, group =", group)  # 👈 ekledik
        session = get_or_create_today_session(group)
        print(">>> DEBUG: session =", session)  # 👈 ekledik
        return Response(PhotoSessionSerializer(session).data)


class InvitationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InvitationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # kullanıcının aldığı davetler
        return GroupInvitation.objects.filter(invitee=self.request.user).select_related('group', 'inviter', 'invitee')

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def respond(self, request, pk=None):
        inv = self.get_object()
        action_ = request.data.get('action')  # 'accept' | 'decline'
        if inv.invitee != request.user or inv.status != 'pending':
            return Response(status=403)
        if action_ == 'accept':
            GroupMembership.objects.get_or_create(user=request.user, group=inv.group)
            inv.status = 'accepted'
        else:
            inv.status = 'declined'
        inv.responded_at = timezone.now()
        inv.save(update_fields=['status', 'responded_at'])
        return Response({'status': inv.status})


class PhotoViewSet(viewsets.ModelViewSet):
    queryset = Photo.objects.all().select_related('user', 'group', 'session')
    permission_classes = [IsAuthenticated, IsOwnerOrReadOnly]

    def get_serializer_class(self):
        if self.action == 'create':
            return PhotoUploadSerializer
        return PhotoSerializer

    def get_queryset(self):
        group_id = self.request.query_params.get('group')
        session_id = self.request.query_params.get('session')
        qs = super().get_queryset()
        if group_id:
            qs = qs.filter(group_id=group_id)
        if session_id == 'today' and group_id:
            group = get_object_or_404(Group, id=group_id)
            if not GroupMembership.objects.filter(group=group, user=self.request.user).exists():
                return Photo.objects.none()
            session = get_or_create_today_session(group)
            qs = qs.filter(group=group, session=session)
        return qs

    def create(self, request, *args, **kwargs):
        group_id = request.data.get('group_id')
        group = get_object_or_404(Group, id=group_id)
        if not GroupMembership.objects.filter(group=group, user=request.user).exists():
            return Response({'detail': 'Bu grubun üyesi değilsiniz.'}, status=403)
        session = get_or_create_today_session(group)
        serializer = self.get_serializer(data=request.data, context={'request': request, 'group': group, 'session': session})
        serializer.is_valid(raise_exception=True)
        photo = serializer.save()
        return Response(PhotoSerializer(photo, context={'request': request}).data, status=201)
        photo = serializer.save()
        for member in group.members.exclude(id=request.user.id):
            Notification.objects.create(
                user=member,
                type="new_photo",
                title="Yeni Fotoğraf",
                message=f"{request.user.username} gruba bir fotoğraf gönderdi.",
                related_group=group,
                related_photo=photo
            )   


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsGroupMember|IsOwnerOrReadOnly]

    def get_queryset(self):
        photo_id = self.request.query_params.get('photo')
        qs = Comment.objects.select_related('user', 'photo', 'photo__group')
        if photo_id:
            qs = qs.filter(photo_id=photo_id)
        return qs

    def perform_create(self, serializer):
        photo = get_object_or_404(Photo, id=self.request.data.get('photo_id'))
        if not GroupMembership.objects.filter(group=photo.group, user=self.request.user).exists():
            raise PermissionError("Grup üyesi değilsiniz")
        serializer.save(user=self.request.user, photo=photo)


class ReactionViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'])
    def set(self, request):
        photo = get_object_or_404(Photo, id=request.data.get('photo_id'))
        if not GroupMembership.objects.filter(group=photo.group, user=request.user).exists():
            return Response(status=403)
        ser = ReactionSerializer(data=request.data, context={'request': request, 'photo': photo})
        ser.is_valid(raise_exception=True)
        obj = ser.save()
        return Response({'reaction': obj.reaction})

    @action(detail=False, methods=['post'])
    def remove(self, request):
        photo = get_object_or_404(Photo, id=request.data.get('photo_id'))
        PhotoReaction.objects.filter(photo=photo, user=request.user).delete()
        return Response(status=204)    
    
    
class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Kullanıcının kendi bildirimleri
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save(update_fields=['is_read'])
        return Response({'status': 'read'})


# ✅ LOGIN / SIGNUP
@api_view(['POST'])
@permission_classes([AllowAny])
def phone_login(request):
    phone = request.data.get('phone')
    password = request.data.get('password')

    if not phone or not password:
        return Response({"error": "Phone and password required"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user = User.objects.get(profile__phone=phone)
    except User.DoesNotExist:
        return Response({"error": "Invalid phone or password"}, status=status.HTTP_400_BAD_REQUEST)

    if not user.check_password(password):
        return Response({"error": "Invalid phone or password"}, status=status.HTTP_400_BAD_REQUEST)

    token, created = Token.objects.get_or_create(user=user)
    return Response({"token": token.key})


@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    phone = request.data.get('phone')
    username = request.data.get('username')
    password = request.data.get('password')

    if not phone or not username or not password:
        return Response({"error": "Phone, username ve password gerekli"}, status=400)

    if User.objects.filter(username=username).exists():
        return Response({"error": "Bu kullanıcı adı zaten alınmış"}, status=400)
    if UserProfile.objects.filter(phone=phone).exists():
        return Response({"error": "Bu telefon numarasıyla zaten kayıt yapılmış"}, status=400)

    try:
        with transaction.atomic():
            user = User.objects.create_user(username=username, password=password)
            profile = UserProfile.objects.create(user=user, phone=phone)
            token, created = Token.objects.get_or_create(user=user)
            return Response({"token": token.key, "username": user.username}, status=201)

    except IntegrityError:
        return Response({"error": "Bu username veya telefon zaten kayıtlı"}, status=400)
    except Exception as e:
        return Response({"error": str(e)}, status=400)