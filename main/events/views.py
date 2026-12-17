from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Event, Category, Registration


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
    
    is_registered = False
    if request.user.is_authenticated and hasattr(request.user, 'student'):
        is_registered = Registration.objects.filter(
            event=event, student=request.user.student, status='registered'
        ).exists()

    context = {
        'event': event,
        'feedbacks': feedbacks,
        'is_registered': is_registered,
    }
    return render(request, 'events/event_detail.html', context)


def placeholder_view(request):
    messages.info(request, "این بخش در فاز بعدی پیاده‌سازی می‌شود.")
    return redirect('event_list')