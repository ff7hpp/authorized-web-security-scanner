"""Request validation and safe account representations."""

from __future__ import annotations

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import User


class UserSerializer(serializers.ModelSerializer[User]):
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "role",
            "account_status",
            "email_verified_at",
            "terms_version",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class RegistrationSerializer(serializers.Serializer[dict[str, object]]):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    password_confirmation = serializers.CharField(write_only=True, trim_whitespace=False)
    terms_version = serializers.CharField(max_length=30)
    terms_accepted = serializers.BooleanField()

    def validate_username(self, value: str) -> str:
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("This username is not available.", code="unique")
        return value

    def validate_email(self, value: str) -> str:
        normalized = value.casefold()
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("This email address is not available.", code="unique")
        return normalized

    def validate(self, attrs: dict[str, object]) -> dict[str, object]:
        if attrs["password"] != attrs["password_confirmation"]:
            raise serializers.ValidationError(
                {"password_confirmation": ["Passwords do not match."]}
            )
        if attrs["terms_accepted"] is not True:
            raise serializers.ValidationError({"terms_accepted": ["Terms acceptance is required."]})
        if attrs["terms_version"] != settings.AUTH_TERMS_VERSION:
            raise serializers.ValidationError({"terms_version": ["Terms version is not accepted."]})
        user = User(username=str(attrs["username"]), email=str(attrs["email"]))
        validate_password(str(attrs["password"]), user=user)
        return attrs


class LoginSerializer(serializers.Serializer[dict[str, str]]):
    identifier = serializers.CharField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class TokenSerializer(serializers.Serializer[dict[str, str]]):
    token = serializers.CharField(write_only=True, max_length=256)


class EmailSerializer(serializers.Serializer[dict[str, str]]):
    email = serializers.EmailField(max_length=254)


class PasswordResetSerializer(TokenSerializer):
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password_confirmation = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs: dict[str, str]) -> dict[str, str]:
        if attrs["new_password"] != attrs["new_password_confirmation"]:
            raise serializers.ValidationError(
                {"new_password_confirmation": ["Passwords do not match."]}
            )
        validate_password(attrs["new_password"])
        return attrs


class ChangePasswordSerializer(serializers.Serializer[dict[str, str]]):
    current_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password_confirmation = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs: dict[str, str]) -> dict[str, str]:
        if attrs["new_password"] != attrs["new_password_confirmation"]:
            raise serializers.ValidationError(
                {"new_password_confirmation": ["Passwords do not match."]}
            )
        validate_password(attrs["new_password"], self.context["request"].user)
        return attrs


class UserUpdateSerializer(serializers.ModelSerializer[User]):
    class Meta:
        model = User
        fields = ["username"]

    def validate_username(self, value: str) -> str:
        user = self.instance
        if user is None:
            return value
        if User.objects.exclude(pk=user.pk).filter(username__iexact=value).exists():
            raise serializers.ValidationError("This username is not available.", code="unique")
        return value
