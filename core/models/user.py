from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    PermissionsMixin,
    Group,
    Permission,
)
from django.utils.translation import gettext_lazy as _

from ..managers import UserManager
from phonenumber_field.modelfields import PhoneNumberField


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model that supports using phone/email as the primary identifier.
    """

    # --- Custom Fields (No default fields are included) ---
    phone = PhoneNumberField(
        _("phone number"),
        region="SY",
        unique=True,
        blank=True,
        null=True,
        help_text=_("User's phone number"),
    )
    username = models.CharField(
        _("username"),
        max_length=150,
        unique=True,
        blank=True,
        null=True,
        help_text=_("Unique username for the user"),
    )
    email = models.EmailField(
        _("email address"),
        unique=True,
        blank=True,
        null=True,
        help_text=_("User's email address"),
    )
    name = models.CharField(
        _("full name"),
        max_length=255,
        null=True,
        blank=True,
        default='',
        help_text=_("User's full name"),
    )
    password = models.CharField(
        _("password"), max_length=128, help_text=_("Hashed password")
    )
    created_at = models.DateTimeField(
        _("date joined"), auto_now_add=True, help_text=_("Date when user was created")
    )
    is_phone_verified = models.BooleanField(
        _("phone verified"),
        default=False,
        help_text=_("Designates whether the user has verified their phone number"),
    )
    is_email_verified = models.BooleanField(
        _("email verified"),
        default=False,
        help_text=_("Designates whether the user has verified their email address"),
    )

    # --- Authentication Fields ---
    is_active = models.BooleanField(
        _("active"),
        default=True,
        help_text=_("Designates whether this user should be treated as active."),
    )
    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_("Designates whether the user can log into this admin site."),
    )
    is_superuser = models.BooleanField(
        _("superuser status"),
        default=False,
        help_text=_(
            "Designates that this user has all permissions without explicitly assigning them."
        ),
    )

    # --- Permissions ---
    groups = models.ManyToManyField(
        Group,
        verbose_name=_("groups"),
        blank=True,
        help_text=_(
            "The groups this user belongs to. A user will get all permissions granted to each of their groups."
        ),
        related_name="core_user_groups",
        related_query_name="user",
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name=_("user permissions"),
        blank=True,
        help_text=_("Specific permissions for this user."),
        related_name="core_user_permissions",
        related_query_name="user",
    )

    # Connect the custom manager
    objects = UserManager()

    # Define the unique identifier used for authentication (e.g., login)
    USERNAME_FIELD = "phone"

    # Define fields required when creating a user via createsuperuser command
    REQUIRED_FIELDS = ["password"]
    
    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")
        ordering = ["-created_at"]

    def __str__(self):
        return self.get_full_name() or self.username or str(self.phone) or self.email or str(self.id)

    def get_full_name(self):
        """Return the user's full name."""
        return self.name if self.name else ""

    def get_short_name(self):
        """Return the short name for the user (first name or username)."""
        if self.name and self.name.strip():
            return self.name.split()[0]
        return self.username or str(self.phone) or self.email or str(self.id)

    # Required for Django Admin access
    def deactivate(self, reason=None):
        """
        Deactivate the user instead of deleting them.
        
        Args:
            reason: Optional reason for deactivation
        """
        self.is_active = False
        self.save()
        
        # You could add logging here if needed
        if reason:
            print(f"User {self.id} deactivated: {reason}")

    def reactivate(self):
        """
        Reactivate a deactivated user.
        """
        self.is_active = True
        self.save()

    def delete(self, using=None, keep_parents=False):
        """
        Override delete to prevent actual deletion.
        Instead, deactivate the user.
        """
        self.deactivate()
        # Return 1 to indicate one row was "affected"
        return 1

    def hard_delete(self, using=None, keep_parents=False):
        """
        Actually delete the user from database.
        Use with caution - this is permanent.
        """
        super().delete(using=using, keep_parents=keep_parents)

    def has_perm(self, perm, obj=None):
        """
        Check user permissions.
        Superusers have all permissions, staff users check their assigned permissions.
        """
        if self.is_superuser:
            return True
        return super().has_perm(perm, obj)

    def has_module_perms(self, app_label):
        """
        Check if user has permissions for a specific app module.
        Superusers have all permissions, staff users check their assigned permissions.
        """
        if self.is_superuser:
            return True
        return super().has_module_perms(app_label)