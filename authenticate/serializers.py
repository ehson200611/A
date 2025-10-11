# authenticate/serializers.py

from django.contrib.auth.models import User
from rest_framework import serializers
from dj_rest_auth.registration.serializers import RegisterSerializer
from allauth.account.adapter import get_adapter
from allauth.account.utils import setup_user_email

class CustomRegisterSerializer(RegisterSerializer):
    first_name = serializers.CharField(required=False, max_length=30, allow_blank=True)
    last_name = serializers.CharField(required=False, max_length=30, allow_blank=True)

    def get_cleaned_data(self):
        data_dict = super().get_cleaned_data()
        data_dict['first_name'] = self.validated_data.get('first_name', '')
        data_dict['last_name'] = self.validated_data.get('last_name', '')
        return data_dict

    def save(self, request):
        adapter = get_adapter()
        user = adapter.new_user(request)
        self.cleaned_data = self.get_cleaned_data()
        adapter.save_user(request, user, self)
        self.custom_signup(request, user)
        setup_user_email(request, user, [])
        
        # Гузоштани ном ва насаб
        if self.cleaned_data.get('first_name'):
            user.first_name = self.cleaned_data['first_name']
        if self.cleaned_data.get('last_name'):
            user.last_name = self.cleaned_data['last_name']
        user.save()
        
        return user

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'is_active', 'date_joined')
        read_only_fields = ('id', 'is_active', 'date_joined')

class PasswordResetSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        """
        Санҷиш, ки почтаи электронӣ вуҷуд дорад
        """
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Корбар бо ин почтаи электронӣ вуҷуд надорад.")
        return value

class PasswordResetConfirmSerializer(serializers.Serializer):
    new_password1 = serializers.CharField(
        max_length=128, 
        write_only=True,
        style={'input_type': 'password'}
    )
    new_password2 = serializers.CharField(
        max_length=128, 
        write_only=True,
        style={'input_type': 'password'}
    )

    def validate(self, data):
        """
        Санҷиш, ки гузарвожаҳо мутобиқанд
        """
        if data['new_password1'] != data['new_password2']:
            raise serializers.ValidationError({
                "new_password2": "Гузарвожаҳо мутобиқ нестанд."
            })
        return data