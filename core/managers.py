from django.contrib.auth.models import BaseUserManager
from django.core.exceptions import ValidationError


class UserManager(BaseUserManager):
    """
    Custom user manager where phone/email/username is unique identifier for authentication.
    Handles user creation and reactivation of inactive users.
    """

    def create_user(
        self, phone=None, email=None, username=None, password=None, **extra_fields
    ):
        """
        Create a new user or reactivate an existing inactive user.
        """
        # Validate that exactly one identifier is provided
        identifiers = {"phone": phone, "email": email, "username": username}
        provided_identifiers = {k: v for k, v in identifiers.items() if v and v.strip()}

        if len(provided_identifiers) != 1:
            raise ValueError(
                "Exactly one of phone, email, or username must be provided."
            )

        identifier_field, identifier_value = next(iter(provided_identifiers.items()))

        # Check if user already exists with this identifier
        filter_kwargs = {identifier_field: identifier_value}
        existing_user = self.model.objects.filter(**filter_kwargs).first()

        if existing_user:
            if existing_user.is_active:
                raise ValidationError(
                    f"A user with this {identifier_field} already exists and is active."
                )
            else:
                # Reactivate the inactive user
                existing_user.is_active = True
                if password:
                    existing_user.set_password(password)

                # Update other fields if provided
                for field, value in extra_fields.items():
                    if hasattr(existing_user, field) and value is not None:
                        setattr(existing_user, field, value)

                existing_user.save(using=self._db)
                return existing_user

        # Create new user
        user = self.model(**filter_kwargs, **extra_fields)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self, phone=None, email=None, username=None, password=None, **extra_fields
    ):
        """
        Create a superuser with the given identifier.
        """
        # Ensure the user has all necessary permissions for a superuser
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(
            phone=phone,
            email=email,
            username=username,
            password=password,
            **extra_fields,
        )
