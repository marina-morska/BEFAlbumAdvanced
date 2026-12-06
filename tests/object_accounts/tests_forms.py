from django.test import TestCase
from model_bakery import baker

from accounts.forms import RegisterForm
from accounts.models import User


class RegisterFormTests(TestCase):
    def test_valid_data_creates_user(self):
        form_data = {
            'username': 'kuma_Lisa',
            'email': 'lisa@gorata.com',
            'display_name': 'Lisa',
            'password1': '12balkana34',
            'password2': '12balkana34',
        }
        form = RegisterForm(data=form_data)

        is_valid = form.is_valid()

        self.assertTrue(is_valid, msg=form.errors)

        user = form.save()
        self.assertTrue(
            User.objects.filter(username='kuma_Lisa').exists(),
        )
        self.assertEqual(user.display_name, 'Lisa')

    def test_duplicate_username_is_rejected(self):
        # User.objects.create_user(username='baba_Meca', password='12lisa34')
        baker.make(User, username='baba_Meca')

        form = RegisterForm(data={
            'username': 'baba_Meca',
            'email': 'meca@balkana.com',
            'display_name': 'Mecana',
            'password1': '12lisa34',
            'password2': '12lisa34',
        })

        is_valid = form.is_valid()

        self.assertFalse(is_valid, msg=form.errors)
        self.assertIn('username', form.errors)
