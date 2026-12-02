from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny

from api.serializers import ExperienceSerializer
from experiences.models import Experience


class ExperienceListView(ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = ExperienceSerializer

    def get_queryset(self):
        queryset = Experience.objects.exclude(
            category=Experience.CategoryChoices.PERSONAL
        )
        category = self.request.query_params.get('category', None)

        if category:
            queryset = queryset.filter(category=category)

        return queryset


class ExperienceDetailView(RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = ExperienceSerializer
    queryset = Experience.objects.exclude(
        category=Experience.CategoryChoices.PERSONAL
    )