from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
# Create your models here.

class User(AbstractUser):

    email = models.EmailField(unique=True)

    def __str__(self):
        return self.username

class Tutor(User):
    bio = models.TextField(blank=True, verbose_name="رزومه و معرفی")
    expertise = models.CharField(max_length=150, verbose_name="حوزه تخصص")

    class Meta:
        verbose_name = "مدرس"
        verbose_name_plural = "مدرسین"

class Student(User):
    student_id = models.CharField(max_length=20, unique=True, verbose_name="شماره دانشجویی")

    class Meta:
        verbose_name = "دانشجو"
        verbose_name_plural = "دانشجویان"

class Category(models.Model):
    cname = models.CharField(max_length=100, unique=True, verbose_name="نام دسته‌بندی")

    def __str__(self):
        return self.cname

    class Meta:
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"
    
class Event(models.Model):
    title = models.CharField(max_length=200, verbose_name="عنوان کارگاه")
    description = models.TextField(verbose_name="توضیحات")
    date = models.DateTimeField(verbose_name="زمان برگزاری")
    capacity = models.PositiveIntegerField(verbose_name="ظرفیت کل")
    poster = models.ImageField(upload_to='posters/', blank=True, null=True, verbose_name="پوستر")
    
    tutors = models.ManyToManyField(Tutor, related_name='events', verbose_name="مدرسین")
    categories = models.ManyToManyField(Category, related_name='events', verbose_name="دسته‌بندی‌ها")

    def __str__(self):
        return self.title

    def get_remaining_capacity(self):
        active_regs = self.registrations.filter(status='registered').count()
        return max(0, self.capacity - active_regs)

    def is_full(self):
        return self.get_remaining_capacity() == 0

    class Meta:
        verbose_name = "رویداد"
        verbose_name_plural = "رویدادها"

class Registration(models.Model):
    STATUS = [
        ('registered', 'ثبت‌نام شده'),
        ('cancelled', 'لغو شده'),
    ]
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='registrations')
    date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS, default='registered')

    def __str__(self):
        return f"{self.student.username} -> {self.event.title}" 

    class Meta:
        unique_together = ('event', 'student')
        verbose_name = "ثبت‌نام"
        verbose_name_plural = "ثبت‌نام‌ها"

class Feedback(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='feedbacks')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='feedbacks')
    rate = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField()
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.event.title} ({self.rate}/5)"

    class Meta:
        unique_together = ('event', 'student')
        verbose_name = "بازخورد"
        verbose_name_plural = "بازخوردها"

























