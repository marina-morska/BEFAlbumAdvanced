from django.test import TestCase
from django.urls import reverse
from experiences.models import Experience


class ExperienceListViewTests(TestCase):
    def test_category_filter_shows_matching_experiences(self):
        sight = Experience.objects.create(
            title='Sea Garden',
            description='A park by the sea',
            category = Experience.CategoryChoices.SIGHTS,
        )

        Experience.objects.create(
            title='A concert',
            description='A concert by the sea',
            category=Experience.CategoryChoices.EUROVISION
        )

        response = self.client.get(
            reverse('experiences:experiences'),
            {'category': Experience.CategoryChoices.SIGHTS},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item.pk for item in response.context['experiences']],
            [sight.pk],
        )