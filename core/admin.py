from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import ValidationError
from import_export.admin import ExportActionMixin, ImportExportModelAdmin

from .models import User

class UserChangeForm(forms.ModelForm):
    """Custom form for user editing with password reset functionality."""

    password1 = forms.CharField(
        label="New password",
        widget=forms.PasswordInput,
        required=False,
        help_text="Leave blank to keep current password",
    )
    password2 = forms.CharField(
        label="Confirm new password",
        widget=forms.PasswordInput,
        required=False,
        help_text="Enter the same password as above for verification",
    )

    class Meta:
        model = User
        fields = "__all__"  # Include all fields

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        return phone if phone else None

    def clean_email(self):
        email = self.cleaned_data.get("email")
        return email if email and email.strip() else None

    def clean_username(self):
        username = self.cleaned_data.get("username")
        return username if username and username.strip() else None

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password1 != password2:
            raise forms.ValidationError("The two password fields didn't match.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password1")
        if password:
            user.set_password(password)

        if commit:
            user.save()
            # Save many-to-many relationships
            if "user_permissions" in self.cleaned_data:
                user.user_permissions.set(self.cleaned_data["user_permissions"])
            if "groups" in self.cleaned_data:
                user.groups.set(self.cleaned_data["groups"])
        return user


class UserCreationForm(forms.ModelForm):
    """Custom form for user creation with multiple identifier fields."""

    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(
        label="Password confirmation", widget=forms.PasswordInput
    )
    phone = forms.CharField(label="Phone number", required=False, max_length=20)
    email = forms.EmailField(label="Email address", required=False)
    username = forms.CharField(label="Username", required=False, max_length=150)

    class Meta:
        model = User
        fields = ("phone", "email", "username", "is_staff", "is_superuser")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make fields optional in the form
        self.fields["phone"].required = False
        self.fields["email"].required = False
        self.fields["username"].required = False
        self.fields["is_staff"].required = False
        self.fields["is_superuser"].required = False
        # Set default values to avoid KeyError
        self.fields["phone"].initial = ""
        self.fields["email"].initial = ""
        self.fields["username"].initial = ""

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        return phone if phone and phone.strip() else None

    def clean_email(self):
        email = self.cleaned_data.get("email")
        return email if email and email.strip() else None

    def clean_username(self):
        username = self.cleaned_data.get("username")
        return username if username and username.strip() else None

    def clean(self):
        cleaned_data = super().clean()
        phone = cleaned_data.get("phone")
        email = cleaned_data.get("email")
        username = cleaned_data.get("username")

        # Count how many identifiers are actually filled (not empty strings)
        filled_identifiers = []
        if phone and phone.strip():
            filled_identifiers.append("phone")
        if email and email.strip():
            filled_identifiers.append("email")
        if username and username.strip():
            filled_identifiers.append("username")

        # Require exactly one identifier to be filled
        if len(filled_identifiers) == 0:
            raise ValidationError(
                "Exactly one of phone, email, or username must be provided."
            )
        elif len(filled_identifiers) > 1:
            raise ValidationError(
                f"Only one identifier is allowed. You provided: {', '.join(filled_identifiers)}. Please fill only one of these fields."
            )

        # Validate uniqueness ONLY for the filled identifier
        if "phone" in filled_identifiers:
            if User.objects.filter(phone=phone.strip()).exists():
                raise ValidationError(
                    {"phone": "A user with this phone number already exists."}
                )

        if "email" in filled_identifiers:
            if User.objects.filter(email=email.strip()).exists():
                raise ValidationError(
                    {"email": "A user with this email already exists."}
                )

        if "username" in filled_identifiers:
            if User.objects.filter(username=username.strip()).exists():
                raise ValidationError(
                    {"username": "A user with this username already exists."}
                )

        # Validate password confirmation
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise ValidationError("Passwords don't match.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])

        # Determine which identifier was actually filled
        filled_identifier = None
        if user.phone:
            filled_identifier = "phone"
        elif user.email and user.email.strip():
            filled_identifier = "email"
        elif user.username and user.username.strip():
            filled_identifier = "username"

        # Set None for empty fields to satisfy uniqueness constraints
        # This prevents "empty value violates uniqueness constraint" errors
        if filled_identifier != "phone":
            user.phone = None
        if filled_identifier != "email":
            user.email = None
        if filled_identifier != "username":
            user.username = None

        # Ensure name is set to avoid KeyError
        if not hasattr(user, "name") or user.name is None:
            user.name = ""

        if commit:
            user.save()
        return user


@admin.register(User)
class UserAdmin(BaseUserAdmin, ImportExportModelAdmin, ExportActionMixin):
    list_display = (
        "phone",
        "email",
        "username",
        "name",
        "is_staff",
        "is_active",
    )
    list_filter = ("is_staff", "is_active", "is_superuser")
    search_fields = ("phone", "email", "name", "username")
    ordering = ("-created_at",)
    readonly_fields = ("last_login", "created_at")

    # Override delete actions to use deactivation instead
    actions = ["deactivate_users", "reactivate_users"]

    # Use custom forms for user creation and editing
    add_form = UserCreationForm
    form = UserChangeForm

    def get_search_results(self, request, queryset, search_term):
        """
        Override get_search_results to include username in search.
        """
        queryset, use_distinct = super().get_search_results(
            request, queryset, search_term
        )

        if search_term:
            from django.db.models import Q

            queryset = queryset.filter(
                Q(phone__icontains=search_term)
                | Q(email__icontains=search_term)
                | Q(name__icontains=search_term)
                | Q(username__icontains=search_term)
            ).distinct()

        return queryset, use_distinct

    def get_autocomplete_results(self, request, term):
        from django.db.models import Q

        if not term:
            return []

        users = (
            self.get_queryset(request)
            .filter(
                Q(phone__icontains=term)
                | Q(email__icontains=term)
                | Q(name__icontains=term)
                | Q(username__icontains=term)
            )
            .distinct()[:50]
        )  # Limit to 50 results

        results = []
        for user in users:
            display_parts = []

            if user.name:
                display_parts.append(user.name)
            elif user.username:
                display_parts.append(user.username)
            else:
                display_parts.append(str(user.id))

            # Add contact info
            contact_parts = []
            if user.phone:
                contact_parts.append(f"📱 {user.phone}")
            if user.email:
                contact_parts.append(f"📧 {user.email}")

            if contact_parts:
                display_parts.append(f"[{', '.join(contact_parts)}]")

            display_text = " ".join(display_parts)

            results.append(
                {
                    "id": user.id,
                    "text": display_text,
                    "selected_text": user.get_full_name()
                    or user.username
                    or str(user.id),
                }
            )

        return results

    fieldsets = (
        (None, {"fields": ("phone", "email", "username", "password1", "password2")}),
        ("Personal Info", {"fields": ("name",)}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "Important Dates",
            {"fields": ("last_login", "created_at"), "classes": ("collapse",)},
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "phone",
                    "email",
                    "username",
                    "password1",
                    "password2",
                    "name",
                    "is_staff",
                    "is_superuser",
                ),
            },
        ),
    )

    # Add filter_horizontal for many-to-many fields
    filter_horizontal = ("groups", "user_permissions")

    # Add readonly fields
    readonly_fields = ("last_login", "created_at")

    def deactivate_users(self, request, queryset):
        """
        Deactivate selected users instead of deleting them.
        """
        count = queryset.count()
        for user in queryset:
            user.deactivate()
        self.message_user(request, f"Successfully deactivated {count} user(s).")

    deactivate_users.short_description = "Deactivate selected users"

    def reactivate_users(self, request, queryset):
        """
        Reactivate selected inactive users.
        """
        count = 0
        for user in queryset:
            if not user.is_active:
                user.reactivate()
                count += 1
        self.message_user(request, f"Successfully reactivated {count} user(s).")

    reactivate_users.short_description = "Reactivate selected users"

    def delete_model(self, request, obj):
        """
        Override delete_model to deactivate instead of delete.
        """
        obj.deactivate()
        self.message_user(
            request, f'User "{obj}" has been deactivated instead of deleted.'
        )

    def delete_queryset(self, request, queryset):
        """
        Override delete_queryset to deactivate instead of delete.
        """
        count = queryset.count()
        for user in queryset:
            user.deactivate()
        self.message_user(
            request,
            f"Successfully deactivated {count} user(s) instead of deleting them.",
        )


class GroupAdmin(admin.ModelAdmin):
    list_display = ("name", "display_permissions")
    filter_horizontal = ("permissions",)
    search_fields = ("name",)

    def display_permissions(self, obj):
        return ", ".join([p.name for p in obj.permissions.all()])

    display_permissions.short_description = "Permissions"


# Unregister the default Group admin and register with our custom admin
admin.site.unregister(Group)
admin.site.register(Group, GroupAdmin)


class PermissionAdmin(admin.ModelAdmin):
    list_display = ("name", "codename", "content_type")
    list_filter = ("content_type",)
    search_fields = ("name", "codename")


admin.site.register(Permission, PermissionAdmin)