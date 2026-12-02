from typing import Any

from django.contrib.auth.forms import UserCreationForm

from accounts.models import User


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'display_name']

    def __init__(self, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.help_text = ''
