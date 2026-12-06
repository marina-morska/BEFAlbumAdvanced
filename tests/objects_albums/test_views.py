from django.test import TestCase
from rest_framework.reverse import reverse

from accounts.models import User
from albums.models import Album


class CreateAlbumViewTests(TestCase):
    def test_logged_user_can_create_album(self):
        user = User.objects.create_user(username='Fan', password='123meca34')
        self.client.force_login(user)

        response = self.client.post(
            reverse('create_album'),
            {'nickname': 'FanFan', 'country': 'Bulgaria'}
        )

        self.assertRedirects(response, reverse('experiences:experiences'))
        self.assertTrue(Album.objects.filter(user=user).exists())