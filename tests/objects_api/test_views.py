
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from experiences.models import Experience


class ExperienceListApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.sight = Experience.objects.create(
            title='Sea Garden',
            description='A park by the sea',
            category=Experience.CategoryChoices.SIGHTS,
        )
        Experience.objects.create(
            title='My walk in Burgas',
            description='A personal exploration',
            category=Experience.CategoryChoices.PERSONAL
        )

    def test_category_filter_returns_only_predefined_matching_experiences(self):
        response = self.client.get(
            reverse('experiences-list'),
            {'category': Experience.CategoryChoices.SIGHTS}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item['id'] for item in response.data], [self.sight.pk])


class ExperienceDetailApiTests(TestCase):
    def test_detail_returns_experience(self):
        experience =  Experience.objects.create(
            title='Sea Garden',
            description='A park by the sea',
            category=Experience.CategoryChoices.SIGHTS,
        )

        response = APIClient().get(
            reverse('experience-detail', args=[experience.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['title'], 'Sea Garden')

    def test_personal_experience_is_not_available_in_api_details(self):
        personal = Experience.objects.create(
            title='My walk in Burgas',
            description='A personal exploration',
            category=Experience.CategoryChoices.PERSONAL
        )

        response = APIClient().get(
            reverse('experience-detail', args=[personal.pk])
        )

        self.assertEqual(response.status_code, 404)

