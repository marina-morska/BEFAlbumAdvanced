from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

User = get_user_model()

class AccountRegistrationTests(TestCase):
    def setUp(self):
        self.fan_group = baker.make(Group, name='Fan')
        self.register_url = reverse('register')
        self.registration_data = {
            'username': 'test_fan',
            'email': 'fan@example.com',
            'display_name': 'Test Fan',
            'password1': '123fan34',
            'password2': '123fan34',
        }

    def test_user_can_register(self):
        response = self.client.post(
            self.register_url,
            self.registration_data
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='test_fan').exists())

    def test_new_user_is_assigned_to_fan_group(self):
        self.client.post(
            self.register_url,
            self.registration_data
        )

        user = User.objects.get(username='test_fan')

        self.assertIn(self.fan_group, user.groups.all())

    def test_new_user_is_logged_in_after_registration(self):
        self.client.post(
            self.register_url,
            self.registration_data
        )

        self.assertIn('_auth_user_id', self.client.session)