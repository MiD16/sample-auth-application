from tokenize import TokenError

import bcrypt
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.hashers import make_password
from django.core.cache import caches
from django.db.models import Q
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework_simplejwt.utils import aware_utcnow

from .models import User


class IdentifierAuthBackend(ModelBackend):
    """
    Authenticates a user using email/phone/username and password.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None

        try:
            # 1. Attempt to retrieve the user by their email address or phone or username
            # Uses iexact for case-insensitive lookup of the email
            user = User.objects.get(
                Q(username__iexact=username)
                | Q(email__iexact=username)
                | Q(phone__iexact=username)
            )

            # 2. Check the provided password against the stored hash
            if user.check_password(password):
                # 3. Ensure the user is marked as active
                if user.is_active:
                    return user

            # If it fails, try matching legacy bcrypt
            hashed = user.password
            if (
                hashed.startswith("$2a$")
                or hashed.startswith("$2b$")
                or hashed.startswith("$2y$")
            ):
                if bcrypt.checkpw(password.encode(), hashed.encode()):
                    # If it works, upgrade to Django’s default hasher
                    user.password = make_password(password)
                    user.save(update_fields=["password"])
                    return user

        except User.DoesNotExist:
            # Important security measure: Run the default password hasher
            # once if the user is not found. This helps mitigate timing attacks.
            User().set_password(password)
            return None

        return None

    def get_user(self, user_id):
        """
        Required by Django's session framework to retrieve a user from the session.
        """
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None


class RedisTokenBlacklist:
    """
    TokenBlacklist implementation using Redis only (no database).
    """

    def __init__(self, token):
        self.token = token
        self.cache = caches["default"]
        self.cache_key = f"blacklist_{token['jti']}"

    def check_blacklist(self):
        """
        Check if the token is blacklisted in Redis.
        """
        if self.cache.get(self.cache_key):
            raise TokenError("Token is blacklisted")

    def blacklist(self):
        """
        Add the token to the Redis blacklist with TTL.
        """
        # Calculate token expiry time
        exp = self.token.get("exp")
        if not exp:
            return  # Can't blacklist a token without expiry

        now = aware_utcnow().timestamp()
        ttl = int(exp - now)

        if ttl > 0:  # Only blacklist if token is not already expired
            # Store in Redis with TTL
            self.cache.set(
                self.cache_key,
                1,  # We just need to know the token is blacklisted
                timeout=ttl,
            )


class JWTAuthenticationWithBlacklist(JWTAuthentication):
    def get_validated_token(self, raw_token):
        """
        Validates the token and checks if it's blacklisted.
        """
        # Get the validated token
        validated_token = super().get_validated_token(raw_token)

        # Check if the token is blacklisted
        blacklist = RedisTokenBlacklist(validated_token)
        try:
            blacklist.check_blacklist()
        except TokenError:
            raise InvalidToken("Token is blacklisted")

        return validated_token
