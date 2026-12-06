from django.test import TestCase

from albums.forms import CreateAlbumForm


class AlbumFormTests(TestCase):
    def test_nickname_must_have_at_least_three_characters(self):
        form = CreateAlbumForm({
            'nickname': 'Bm',
            'country': 'Bulgaria'
        })

        self.assertFalse(form.is_valid())
        self.assertIn('nickname', form.errors)



