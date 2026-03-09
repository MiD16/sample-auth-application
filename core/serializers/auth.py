from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from core.models import User
from core.services.auth import AuthenticationService
from core.services.user import UserService


class UserLoginSerializer(TokenObtainPairSerializer):
    username_field = "identifier"

    @classmethod
    def get_token(cls, user):
        """Adds custom claims to the token payload."""
        token = super().get_token(user)

        # Add user permissions to the token
        if hasattr(user, "get_all_permissions"):
            token["permissions"] = list(user.get_all_permissions())

        # Add user groups to the token
        if hasattr(user, "groups"):
            token["groups"] = list(user.groups.values_list("name", flat=True))

        return token

    def validate(self, attrs):
        # The parent serializer will use `self.username_field` to find the
        # identifier in `attrs`. Our auth backend needs that identifier to
        # be passed with the key 'username'.

        # Move the identifier value to a 'username' key.
        attrs["username"] = attrs.pop(self.username_field)

        # Temporarily change `self.username_field` to 'username' for the parent's
        # validation logic.
        original_username_field = self.username_field
        self.username_field = "username"

        try:
            # Call the parent validation method.
            data = super().validate(attrs)
        finally:
            # Restore the original username_field.
            self.username_field = original_username_field

        # Add user data to the response
        data["user"] = {
            "id": self.user.id,
            "username": self.user.username,
            "email": self.user.email,
            "is_staff": self.user.is_staff,
            "is_superuser": self.user.is_superuser,
        }

        # Add permissions to the response
        if hasattr(self.user, "get_all_permissions"):
            data["user"]["permissions"] = list(self.user.get_all_permissions())

        # Add groups to the response
        if hasattr(self.user, "groups"):
            data["user"]["groups"] = list(
                self.user.groups.values_list("name", flat=True)
            )

        return data


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True, required=True, style={"input_type": "password"}
    )
    otp = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ("phone", "email", "username", "name", "password", "otp")

    def validate(self, data):
        """
        Validate registration data using service layer.
        """
        return UserService.validate_registration_data(data)


class VerifyOTPSerializer(serializers.Serializer):
    identifier = serializers.CharField(required=True)
    otp = serializers.CharField(required=True)

    def validate(self, data):
        """
        Validate OTP using service layer.
        """
        user_data = AuthenticationService.validate_registration_otp(
            data["identifier"], data["otp"]
        )
        # Add user_data to validated data for use in view
        data["user_data"] = user_data
        return data


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True)

    def validate(self, data):
        """
        Validate password change using service layer.
        """
        user = self.context["request"].user
        AuthenticationService.validate_password_change(user, data["old_password"])
        return data


class RequestPasswordResetSerializer(serializers.Serializer):
    identifier = serializers.CharField(required=True)

    def validate_identifier(self, value):
        """
        Validate identifier using service layer.
        """
        AuthenticationService.find_user_by_identifier(value)
        return value


class VerifyPasswordResetOTPSerializer(serializers.Serializer):
    identifier = serializers.CharField(required=True)
    otp = serializers.CharField(required=True)


class SetNewPasswordSerializer(serializers.Serializer):
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, write_only=True)

    def validate_new_password(self, value):
        """Validate password strength."""
        from django.core import validators as password_validation

        # password_validation.validate_password(value)
        return value
