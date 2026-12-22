from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Event, Category, Registration, Feedback
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from .forms import StudentSignUpForm, TutorSignUpForm, EventForm, FeedbackForm
import json
import os
import requests
from django.http import JsonResponse

def event_list(request):
    categories = Category.objects.all()
    category_id = request.GET.get('category')
    search_query = request.GET.get('q', '')

    events = Event.objects.all().order_by('-date')
    

    if category_id:
        events = events.filter(categories__id=category_id)
    if search_query:
        events = events.filter(title__icontains=search_query)

    context = {
        'events': events,
        'categories': categories,
        'selected_category': category_id,  
        'search_query': search_query,
        
    }
    return render(request, 'events/event_list.html', context)


def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    feedbacks = event.feedbacks.all().order_by('-date')
    feedback_form = FeedbackForm()
    is_registered = False
    if request.user.is_authenticated and hasattr(request.user, 'student'):
        is_registered = Registration.objects.filter(
            event=event, student=request.user.student, status='registered'
        ).exists()

    context = {
        'event': event,
        'feedbacks': feedbacks,
        'is_registered': is_registered,
        'feedback_form': feedback_form,
    }
    return render(request, 'events/event_detail.html', context)


def placeholder_view(request):
    messages.info(request, "این بخش در فاز بعدی پیاده‌سازی می‌شود.")
    return redirect('event_list')



def register_view(request):
    role = request.GET.get('role', 'student')
    FormClass = TutorSignUpForm if role == 'tutor' else StudentSignUpForm

    if request.method == 'POST':
        form = FormClass(request.POST)
        if form.is_valid():
            user = form.save()   
            login(request, user) 
            return redirect('event_list')
    else:
        form = FormClass()

    return render(request, 'events/register.html', {'form': form, 'role': role})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('event_list')
    else:
        form = AuthenticationForm()

    return render(request, 'events/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('event_list')










@login_required
def register_event(request, pk):
    event = get_object_or_404(Event, pk=pk)

    if not hasattr(request.user, 'student'):
        messages.error(request, 'فقط دانشجویان می‌توانند در کارگاه‌ها ثبت‌نام کنند.')
        return redirect('event_detail', pk=pk)

    student = request.user.student
    
    if Registration.objects.filter(student=student, event=event).exists():
        messages.warning(request, 'شما قبلاً در این کارگاه ثبت‌نام کرده‌اید.')
    elif event.registrations.count() >= event.capacity:
        messages.error(request, 'ظرفیت این کارگاه تکمیل شده است.')
    else:
        Registration.objects.create(student=student, event=event)
        messages.success(request, 'ثبت‌نام شما با موفقیت انجام شد.')

    return redirect('event_detail', pk=pk)


@login_required
def unregister_event(request, pk):
    event = get_object_or_404(Event, pk=pk)

    if hasattr(request.user, 'student'):
        Registration.objects.filter(student=request.user.student, event=event).delete()
        messages.success(request, 'ثبت‌نام شما با موفقیت لغو شد.')

    return redirect('event_detail', pk=pk)


@login_required
def dashboard(request):
    if hasattr(request.user, 'tutor'):
        my_events = Event.objects.filter(tutors=request.user.tutor)
        return render(request, 'events/tutor_dashboard.html', {'events': my_events})

    elif hasattr(request.user, 'student'):
        my_registrations = Registration.objects.filter(student=request.user.student).select_related('event')
        return render(request, 'events/student_dashboard.html', {'registrations': my_registrations})

    return redirect('event_list')


@login_required
def event_create(request):
    if not hasattr(request.user, 'tutor'):
        messages.error(request, 'فقط مدرسان می‌توانند کارگاه جدید ایجاد کنند.')
        return redirect('event_list')

    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save()
            event.tutors.add(request.user.tutor)
            messages.success(request, 'کارگاه جدید با موفقیت ایجاد شد.')
            return redirect('dashboard')
    else:
        form = EventForm()

    return render(request, 'events/event_form.html', {'form': form, 'is_edit': False})


@login_required
def event_edit(request, pk):
    event = get_object_or_404(Event, pk=pk)

    if not hasattr(request.user, 'tutor') or request.user.tutor not in event.tutors.all():
        messages.error(request, 'شما اجازه ویرایش این کارگاه را ندارید.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, 'تغییرات کارگاه ذخیره شد.')
            return redirect('dashboard')
    else:
        form = EventForm(instance=event)

    return render(request, 'events/event_form.html', {'form': form, 'is_edit': True})


@login_required
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)

    if hasattr(request.user, 'tutor') and request.user.tutor in event.tutors.all():
        if request.method == 'POST':
            event.delete()
            messages.success(request, 'کارگاه حذف شد.')
    return redirect('dashboard')


@login_required
def add_feedback(request, pk):
    event = get_object_or_404(Event, pk=pk)

    if not hasattr(request.user, 'student'):
        messages.error(request, 'فقط دانشجویان می‌توانند نظر ثبت کنند.')
        return redirect('event_detail', pk=pk)

    student = request.user.student
    is_registered = Registration.objects.filter(
        event=event, student=student, status='registered'
    ).exists()

    if not is_registered:
        messages.error(request, 'برای ثبت نظر باید ابتدا در این کارگاه ثبت‌نام کرده باشید.')
        return redirect('event_detail', pk=pk)

    if request.method == 'POST':
        existing_feedback = Feedback.objects.filter(event=event, student=student).first()
        form = FeedbackForm(request.POST, instance=existing_feedback)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.event = event
            feedback.student = student
            feedback.save()
            messages.success(request, 'نظر شما با موفقیت ثبت شد.')
        else:
            messages.error(request, 'لطفاً امتیاز (بین ۱ تا ۵) و متن نظر را به درستی وارد کنید.')

    return redirect('event_detail', pk=pk)

def ai_chat(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'فقط درخواست POST مجاز است.'}, status=405)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
    except json.JSONDecodeError:
        return JsonResponse({'error': 'فرمت داده نامعتبر است.'}, status=400)

    if not user_message:
        return JsonResponse({'reply': 'لطفاً پیام خود را بنویسید.'})

    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        return JsonResponse({'reply': 'کلید API تنظیم نشده است.'}, status=500)

    # گرفتن خلاصه‌ی کارگاه‌ها از دیتابیس برای دادن کانتکست به هوش مصنوعی
    events = Event.objects.all()
    if events.exists():
        events_info = "\n".join([
            f"- {e.title} | تاریخ: {e.date.strftime('%Y-%m-%d %H:%M')} | ظرفیت: {e.capacity}"
            for e in events
        ])
    else:
        events_info = "در حال حاضر هیچ کارگاهی ثبت نشده است."

    system_prompt = f"""تو دستیار هوشمند یک پلتفرم ثبت‌نام کارگاه‌ها و رویدادهای دانشگاهی هستی.
فقط به زبان فارسی، کوتاه، دقیق و صمیمی جواب بده.
اطلاعات کارگاه‌های فعلی سایت:
{events_info}

سؤال کاربر: {user_message}"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key.strip()}"
    payload = {
        "contents": [
            {
                "parts": [{"text": system_prompt}]
            }
        ]
    }

    try:
        response = requests.post(url, json=payload, timeout=20)
        response.raise_for_status()
        res_json = response.json()
        reply = res_json['candidates'][0]['content']['parts'][0]['text']
        return JsonResponse({'reply': reply})
    except Exception as e:
        return JsonResponse({'reply': f'خطا در ارتباط با هوش مصنوعی: {str(e)}'}, status=500)