from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from accounts.models import User


class AccountRegistrationViewTest(TestCase):
    def test_valid_registration_creates_and_logs_in_user(self):
        registration_data = {
            'username': 'Zayo_Bayo',
            'email': 'zayo@balkana.com',
            'display_name': 'Zayko',
            'password1': '12meca34',
            'password2': '12meca34',
        }

        response = self.client.post(
            reverse('register'),
            data=registration_data,
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], reverse('create_album'))

        user = User.objects.get(username='Zayo_Bayo')
        self.assertEqual(
            str(self.client.session['_auth_user_id']),
            str(user.pk),
        )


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

