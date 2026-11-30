from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.hashers import check_password
from rest_framework.authentication import SessionAuthentication

from .services import resolve


class ReadOnlyPasswordBackend(ModelBackend):
    """Verify Django password hashes without a credential write on login."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        users = get_user_model()
        if username is None:
            username = kwargs.get(users.USERNAME_FIELD)
        if username is None or password is None:
            return None
        try:
            user = users._default_manager.get_by_natural_key(username)
        except users.DoesNotExist:
            users().set_password(password)  # Keep Django's unknown-user hashing path.
            return None
        # The default model setter would rehash stale credentials on login.
        # Credential maintenance is separate from the runtime identity role.
        if check_password(password, user.password) and self.user_can_authenticate(user):
            return user
        return None


class VerifiedSession(SessionAuthentication):
    def authenticate(self, request):
        result = resolve(request._request)
        if result is not None:
            self.enforce_csrf(request)
        return result

    def authenticate_header(self, request):
        return "Session"
