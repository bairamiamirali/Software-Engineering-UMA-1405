from django.contrib.auth.forms import UserCreationForm
from .models import Student, Tutor, Event, Feedback
from django import forms

class StudentSignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Student
        fields = ('username', 'email', 'first_name', 'last_name')


class TutorSignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = Tutor
        fields = ('username', 'email', 'first_name', 'last_name')


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ('title', 'description', 'categories', 'date', 'capacity', 'poster')
        widgets = {
            'date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ('rate', 'comment')
        widgets = {
            'rate': forms.NumberInput(attrs={
                'min': 1, 'max': 5,
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500'
            }),
            'comment': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'نظر خود را درباره این کارگاه بنویسید...',
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500'
            }),
        }
        labels = {
            'rate': 'امتیاز (۱ تا ۵)',
            'comment': 'متن نظر',
        }