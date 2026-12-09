from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailOrUsernameBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        user_model = get_user_model()
        identifier = username or kwargs.get(user_model.USERNAME_FIELD)
        if not identifier or password is None:
            return None

        try:
            user = user_model._default_manager.get_by_natural_key(identifier)
        except user_model.DoesNotExist:
            matches = list(
                user_model._default_manager.filter(email__iexact=identifier)[:2]
            )
            if len(matches) != 1:
                user_model().set_password(password)
                return None
            user = matches[0]

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
