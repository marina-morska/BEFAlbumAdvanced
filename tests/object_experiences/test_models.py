from django.test import SimpleTestCase

from experiences.models import Experience


class ExperiencePropertyTests(SimpleTestCase):   #UNIT
    def test_eurovision_experience_has_five_stars(self):
        experience = Experience(category=Experience.CategoryChoices.EUROVISION)

        self.assertEqual(experience.stars, 5)
        self.assertEqual(experience.star_display, '⭐⭐⭐⭐⭐')