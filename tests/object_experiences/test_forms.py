from django.test import SimpleTestCase

from experiences.forms import ExperienceSearchForm


class ExperienceSearchFormTests(SimpleTestCase):   # Integration
    def test_query_shorter_than_three_chars_is_invalid(self):
        form = ExperienceSearchForm(data={'query': 'bf'})

        self.assertFalse(form.is_valid())
        self.assertIn('query', form.errors)
