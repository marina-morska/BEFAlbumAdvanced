from django import forms
from experiences.models import Experience

class PersonalExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        fields = ['title', 'description', 'image']
        labels = {
            'title': 'Experience title',
            'description': 'Description',
            'image': 'Image'
        }
        error_messages = {
            'title': {'required': 'Please, enter a title for your experience.'},
            'description': {'required': 'Please, describe your experience.'},
        }


class ExperienceFilterForm(forms.Form):
    category = forms.ChoiceField(
        required=False,
        label='Category',
        choices = [
            ('', 'All Categories'),
            *Experience.CategoryChoices.choices,
        ],
    )


class ExperienceSearchForm(forms.Form):
    query = forms.CharField(
        required=False,
        min_length=3,
        max_length=20,
        label='Search Experience',
        widget=forms.TextInput(
            attrs={'placeholder': 'Search ...'}
        ),
    )