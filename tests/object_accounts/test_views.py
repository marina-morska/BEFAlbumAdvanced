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
        self.assertEqual(response['Location'], reverse('create_album'))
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


class AccountLoginViewTest(TestCase):
    def setUp(self):
        self.password = '12meca34'
        self.user = baker.make(User, username='Zmeyka')
        self.user.set_password(self.password)
        self.user.save(update_fields=['password'])

    def test_login_without_album_redirects_to_create_album(self):
        response = self.client.post(
            reverse('login'),{
                'username': 'Zmeyka',
                'password': '12meca34',
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], reverse('create_album'))
        self.assertNotIn('album_id', self.client.session)

