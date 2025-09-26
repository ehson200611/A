# authenticate/views.py

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.urls import reverse
from .serializers import UserSerializer, PasswordResetSerializer, PasswordResetConfirmSerializer

class UserProfileView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        from dj_rest_auth.registration.views import RegisterView as BaseRegisterView
        base_view = BaseRegisterView()
        response = base_view.post(request)
        return response

class ConfirmEmailView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, key):
        from allauth.account.views import ConfirmEmailView as BaseConfirmEmailView
        return BaseConfirmEmailView.as_view()(request, key=key)

class PasswordResetView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            try:
                user = User.objects.get(email=email)
                
                # Сохтани token барои reset кардан
                token = default_token_generator.make_token(user)
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                
                # Сохтани URL барои reset кардан
                reset_url = f"{request.scheme}://{request.get_host()}/api/auth/password-reset-confirm/{uid}/{token}/"
                
                # Фиристодани email
                send_mail(
                    subject="Барои гузарвожаи худ тағир диҳед",
                    message=f"""
Салом {user.username},

Шумо дархост кардед, ки гузарвожаи худро аз нав насб кунед.
Барои идома додан, лутфан ба ин суроға клик кунед:
{reset_url}

Агар шумо ин дархостро накардедед, лутфан ин паёмро нодида гиред.

Бо эҳтиром,
Дастаи Aplus
                    """,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                
                return Response({"detail": "Паёми электронӣ барои тағир додани гузарвожа фиристода шуд."})
                
            except User.DoesNotExist:
                return Response({"detail": "Корбар бо ин email ёфт нашуд."}, status=status.HTTP_404_NOT_FOUND)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, uidb64, token):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        if serializer.is_valid():
            try:
                uid = force_str(urlsafe_base64_decode(uidb64))
                user = User.objects.get(pk=uid)
                
                if default_token_generator.check_token(user, token):
                    new_password = serializer.validated_data['new_password1']
                    
                    # Санҷиши гузарвожа
                    try:
                        validate_password(new_password, user)
                    except ValidationError as e:
                        return Response({"detail": list(e.messages)}, status=status.HTTP_400_BAD_REQUEST)
                    
                    # Тағири гузарвожа
                    user.set_password(new_password)
                    user.save()
                    
                    return Response({"detail": "Гузарвожа бо муваффақият тағир дода шуд."})
                else:
                    return Response({"detail": "Token нодуруст ё мӯҳлаташ гузаштааст."}, status=status.HTTP_400_BAD_REQUEST)
                    
            except (TypeError, ValueError, OverflowError, User.DoesNotExist):
                return Response({"detail": "ID-и корбар нодуруст аст."}, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def google_login(request):
    """Google OAuth2 login endpoint"""
    return Response({
        "message": "Барои Google OAuth, ба ин суроға равед: /accounts/google/login/",
        "url": "/accounts/google/login/"
    })