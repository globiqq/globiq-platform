from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.hashers import check_password
from rest_framework.authentication import SessionAuthentication

from .models import EmailCredential
from .services import resolve


class ReadOnlyPasswordBackend(ModelBackend):
    """Verify Django password hashes without a credential write on login.

    Only a verified canonical email names an account. A username never does.
    """

    def authenticate(self, request, email_key=None, password=None):
        if email_key is None or password is None:
            return None
        credential = EmailCredential.objects.select_related("user").filter(
            email_key=email_key, state=EmailCredential.State.VERIFIED,
        ).first()
        if credential is None:
            get_user_model()().set_password(password)  # Keep Django's unknown-user hashing path.
            return None
        user = credential.user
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
