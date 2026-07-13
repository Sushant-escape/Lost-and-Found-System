from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.shortcuts import render, redirect

from ..forms import UserRegisterForm
from ..models import LostItem, FoundItem


def home_view(request):
    recent_lost = LostItem.objects.all()[:6]
    recent_found = FoundItem.objects.all()[:6]
    return render(request, 'core/home.html', {
        'recent_lost': recent_lost,
        'recent_found': recent_found,
    })


# def register_view(request):
#     if request.method == 'POST':
#         form = UserRegisterForm(request.POST)

#         if form.is_valid():
#             print("FORM IS VALID")
#             user = form.save()
#             login(request, user)
#             messages.success(request, f"Welcome, {user.full_name}! Your account was created.")
#             return redirect('dashboard')
#         else:
#             print("FORM ERRORS:")
#             print(form.errors)      # <-- Add this

#     else:
#         form = UserRegisterForm()

#     return render(request, 'core/register.html', {'form': form})


def register_view(request):
    if request.method == 'POST':
        print("POST DATA =", request.POST)

        form = UserRegisterForm(request.POST)

        if form.is_valid():
            print("FORM VALID")
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.full_name}! Your account was created.")
            return redirect('dashboard')
        else:
            print("FORM ERRORS =", form.errors)

    else:
        form = UserRegisterForm()

    return render(request, 'core/register.html', {'form': form})



def login_view(request):
    """User.login()"""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user is not None:
                login(request, user)
                messages.success(request, "Logged in successfully.")
                if user.is_admin_role() or user.is_superuser:
                    return redirect('admin_dashboard')
                return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


@login_required
def dashboard_view(request):
    my_lost = LostItem.objects.filter(reported_by=request.user)
    my_found = FoundItem.objects.filter(placed_by=request.user)
    return render(request, 'core/dashboard.html', {
        'my_lost': my_lost,
        'my_found': my_found,
    })
