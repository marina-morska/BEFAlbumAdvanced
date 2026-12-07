from django.test import TestCase
from model_bakery import baker

from badges.services import award_badges
from accounts.models import User
from albums.models import CollectedExperience
from badges.models import AlbumBadge
from experiences.models import Experience


class AwardBadgesTests(TestCase):
    def test_collecting_all_sights_awards_category_badge(self):
        user = User.objects.create_user(username='fan', password='123fan34')
        album = baker.make('Album', user=user, nickname='Fan', country='UK')
        badge = baker.make('Badge', name='Burgas Treasures')

        for number in range(Experience.PREDEFINED_EXPERIENCES_PER_CATEGORY):
            experience = baker.make(
                'Experience',
                category=Experience.CategoryChoices.SIGHTS,
                title=f'Sight {number}',
           )

            CollectedExperience.objects.create(
                album=album,
                experience=experience,
            )

        award_badges(album)

        self.assertTrue(
            AlbumBadge.objects.filter(album=album, badge=badge).exists()
        )

    def test_star_badge_is_awarded_when_album_reaches_threshold(self):
       user = baker.make(User)
       album = baker.make('Album', user=user)
       badge = baker.make('Badge', name='Star Collector I', stars_required=15)

       for number in range(3):
           experience = baker.make(
               'Experience',
               title=f'Song {number}',
               category=Experience.CategoryChoices.EUROVISION,
           )
           CollectedExperience.objects.create(album=album, experience=experience)

           award_badges(album)