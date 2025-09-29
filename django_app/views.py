from django.shortcuts import render

def home(request):
    """Home view that displays the greeting message."""
    return render(request, 'django_app/home.html')
