from django.test import TestCase
from model_bakery import baker
from rest_framework.reverse import reverse

from accounts.models import User
from albums.models import Album, CollectedExperience, Memory
from experiences.models import Experience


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


class MemoryFlowTests(TestCase):
    def test_album_owner_can_create_memory(self):
        user = baker.make(User)
        album = baker.make(Album, user=user)
        experience = baker.make(
            Experience,
            category=Experience.CategoryChoices.SIGHTS,
        )
        CollectedExperience.objects.create(album=album, experience=experience)
        self.client.force_login(user)

        response = self.client.post(
            reverse('create_memory', kwargs={'experience_pk': experience.pk}),
            {'note': 'Lovely experience'}
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Memory.objects.filter(album=album,experience=experience)
            .exists()
        )

    def test_user_cannot_view_another_users_memory(self):
        owner = baker.make(User)
        owner_album = baker.make(Album, user=owner)
        experience = baker.make(Experience)
        memory = baker.make(Memory, album=owner_album, experience=experience)
        other_user = baker.make(User)
        baker.make(Album, user=other_user)
        self.client.force_login(other_user)

        response = self.client.get(
            reverse('memory_details', kwargs={'pk': memory.pk}),
        )

        self.assertEqual(response.status_code, 404)