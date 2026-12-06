from django.test import TestCase
from model_bakery import baker

from accounts.models import User
from albums.models import Album, CollectedExperience
from experiences.models import Experience


class CollectedExperienceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='FAn',
            password='12meca34',
        )

        self.album = baker.make(
            Album,
            user=self.user,
            nickname='Fan_two',
            country='France',
        )

        self.experience = baker.make(
            Experience,
            title='Sea garden',
            description='A walk by the sea',
            category=Experience.CategoryChoices.SIGHTS,
        )

    def test_collected_experience_creation(self):
        self.assertIsNotNone(self.album)
        self.assertIsNotNone(self.experience)

    def test_collecting_experience_updates_album_stars(self):   # integration test
        CollectedExperience.objects.create(
            album=self.album,
            experience=self.experience,
        )

        self.album.refresh_from_db()
        self.assertEqual(self.album.collected_stars, 2)