from django.contrib.auth.forms import UserCreationForm
from .models import Student, Tutor, Event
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
        fields = ('title', 'description', 'category', 'date', 'capacity', 'location')
        widgets = {
            'date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }