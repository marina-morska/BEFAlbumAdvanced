from django.views.generic import ListView

from badges.models import Badge


class BadgeListView(ListView):
    model = Badge
    template_name = 'badges/badge_list.html'
    context_object_name = 'badges'
    ordering = ['stars_required', 'name']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        badges = context['badges']
        category_badge_names = {
            'Burgas Treasures',
            'Eurovision Fever',
            'Beyond Burgas',
            'Taste Bulgaria',
        }
        badge_groups = [
            {
                'title': 'Category badges',
                'description': 'Complete every experience in a category.',
                'badges': [badge for badge in badges if badge.name in category_badge_names],
            },
            {
                'title': 'Explorer badges',
                'description': 'Reach major collection milestones.',
                'badges': [
                    badge for badge in badges
                    if badge.stars_required == 0 and badge.name not in category_badge_names
                ],
            },
            {
                'title': 'Star badges',
                'description': 'Earn stars by collecting experiences.',
                'badges': [badge for badge in badges if badge.stars_required > 0],
            },
        ]
        context['badge_groups'] = [group for group in badge_groups if group['badges']]
        return context


