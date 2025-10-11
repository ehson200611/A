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
        try:
            from dj_rest_auth.registration.serializers import RegisterSerializer
            from allauth.account import app_settings as allauth_settings
            from allauth.account.utils import complete_signup
            from allauth.account.models import EmailAddress
            
            serializer = RegisterSerializer(data=request.data)
            if serializer.is_valid():
                # Сохтани корбар
                user = serializer.save(request)
                
                # Фаъол кардани корбар агар тасдиқи email лозим набошад
                if not allauth_settings.EMAIL_VERIFICATION:
                    user.is_active = True
                    user.save()
                
                # Илова кардани почтаи электронӣ
                if allauth_settings.EMAIL_VERIFICATION:
                    EmailAddress.objects.add_email(request, user, user.email, confirm=True)
                
                complete_signup(request, user, allauth_settings.EMAIL_VERIFICATION, None)
                
                return Response({
                    "detail": "Бақайдгирӣ бо муваффақият анҷом ёфт.",
                    "user": {
                        "id": user.id,
                        "username": user.username,
                        "email": user.email
                    }
                }, status=status.HTTP_201_CREATED)
            
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({
                "detail": f"Хатоги дар бақайдгирӣ: {str(e)}"
            }, status=status.HTTP_400_BAD_REQUEST)

class ConfirmEmailView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, key):
        try:
            from allauth.account.models import EmailConfirmation, EmailConfirmationHMAC
            
            # Кӯшиш кардани тасдиқ бо HMAC
            confirmation = EmailConfirmationHMAC.from_key(key)
            if confirmation:
                confirmation.confirm(request)
                return Response({
                    "detail": "Почтаи электронӣ бо муваффақият тасдиқ шуд."
                }, status=status.HTTP_200_OK)
            
            # Кӯшиш кардани тасдиқ бо key
            try:
                confirmation = EmailConfirmation.objects.get(key=key.lower())
                confirmation.confirm(request)
                return Response({
                    "detail": "Почтаи электронӣ бо муваффақият тасдиқ шуд."
                }, status=status.HTTP_200_OK)
            except EmailConfirmation.DoesNotExist:
                pass
                
            return Response({
                "detail": "Калиди тасдиқ нодуруст ё мӯҳлаташ гузаштааст."
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            return Response({
                "detail": f"Хатоги дар тасдиқи почта: {str(e)}"
            }, status=status.HTTP_400_BAD_REQUEST)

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
                
                # Фиристодани email бо паёми тоҷикӣ
                send_mail(
                    subject="Барои гузарвожаи худ тағир диҳед - Aplus.tj",
                    message=f"""
Салом {user.username},

Шумо дархост кардед, ки гузарвожаи худро аз нав насб кунед.
Барои идома додан, лутфан ба ин суроға клик кунед:
{reset_url}

Агар шумо ин дархостро накардедед, лутфан ин паёмро нодида гиред.

Бо эҳтиром,
Дастаи Aplus.tj
                    """,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[user.email],
                    fail_silently=False,
                )
                
                return Response({
                    "detail": "Паёми электронӣ барои тағир додани гузарвожа фиристода шуд."
                })
                
            except User.DoesNotExist:
                # Барои амният, ҳатто агар корбар вуҷуд надошта бошад, паёми муваффақият фиристед
                return Response({
                    "detail": "Агар почтаи электронӣ дар системаи мо вуҷуд дошта бошад, паёми тағири гузарвожа фиристода мешавад."
                })
        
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
                        return Response({
                            "detail": list(e.messages)
                        }, status=status.HTTP_400_BAD_REQUEST)
                    
                    # Тағири гузарвожа
                    user.set_password(new_password)
                    user.save()
                    
                    return Response({
                        "detail": "Гузарвожа бо муваффақият тағир дода шуд."
                    })
                else:
                    return Response({
                        "detail": "Токен нодуруст ё мӯҳлаташ гузаштааст."
                    }, status=status.HTTP_400_BAD_REQUEST)
                    
            except (TypeError, ValueError, OverflowError, User.DoesNotExist):
                return Response({
                    "detail": "ID-и корбар нодуруст аст."
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def google_login(request):
    """Google OAuth2 login endpoint"""
    return Response({
        "message": "Барои Google OAuth, ба суроғаи зерин равед:",
        "login_url": "/accounts/google/login/",
        "instructions": "Лутфан ба суроғаи боло равед ва ба воситаи Google ворид шавед"
    })