# aplus/urls.py

from django.contrib import admin
from django.urls import path, include, re_path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

# Swagger imports
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Custom views
from authenticate.views import (
    UserProfileView, 
    RegisterView, 
    ConfirmEmailView, 
    PasswordResetView, 
    PasswordResetConfirmView,
    google_login
)

schema_view = get_schema_view(
   openapi.Info(
      title="Aplus API",
      default_version='v1',
      description="API endpoints бо JWT аутентификатсия, Email ва Google OAuth",
      terms_of_service="https://www.google.com/policies/terms/",
      contact=openapi.Contact(email="nekruzifiruz4@gmail.com"),
      license=openapi.License(name="BSD License"),
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Django Admin
    path("admin/", admin.site.urls),

    # Auth endpoints
    path("api/auth/register/", RegisterView.as_view(), name="register"),
    path("api/auth/confirm-email/<str:key>/", ConfirmEmailView.as_view(), name="confirm_email"),
    path("api/auth/login/", TokenObtainPairView.as_view(), name="login"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="refresh"),
    path("api/auth/profile/", UserProfileView.as_view(), name="user_profile"),
    path("api/auth/password-reset/", PasswordResetView.as_view(), name="password_reset"),
    path("api/auth/password-reset-confirm/<uidb64>/<token>/", PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("api/auth/google/", google_login, name="google_login"),

    # REST Auth endpoints (барои feature-ҳои иловагӣ)
    path('api/auth/', include('dj_rest_auth.urls')),
    path('api/auth/registration/', include('dj_rest_auth.registration.urls')),

    # Swagger docs
    re_path(r"^swagger(?P<format>\.json|\.yaml)$", schema_view.without_ui(cache_timeout=0), name="schema-json"),
    path("swagger/", schema_view.with_ui("swagger", cache_timeout=0), name="schema-swagger-ui"),
    path("redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="schema-redoc"),
]