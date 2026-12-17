from django.contrib import admin
from .models import User, Tutor, Student, Category, Event, Registration, Feedback
# Register your models here.

admin.site.register(User)
admin.site.register(Tutor)
admin.site.register(Student)
admin.site.register(Category)
admin.site.register(Event)
admin.site.register(Registration)
admin.site.register(Feedback)