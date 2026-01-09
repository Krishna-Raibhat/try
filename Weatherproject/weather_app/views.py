import requests
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from weather_app.forms import CustomerCreationForm
from .models import Customer


def home(request):
    return render(request, "home.html")

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import CustomerCreationForm

# Register view
def register_view(request):
    if request.method == "POST":
        form = CustomerCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            messages.success(request, "Account created successfully! You can now log in.")
            return redirect('login')
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = CustomerCreationForm()
    return render(request, "register.html", {"form": form})


# Login view
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Welcome {user.username}!")
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, "login.html")
    

# Logout view
def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect("login")

    return render(request, "login.html", {"form": form})
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import requests

@login_required
def dashboard(request):
    city = request.GET.get("city", "Kathmandu")
    selected_hour = request.GET.get("hour")

    # 1️⃣ Get city coordinates using Open-Meteo Geocoding API
    geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
    geo_data = requests.get(geo_url).json()
    if "results" in geo_data:
        lat = geo_data["results"][0]["latitude"]
        lon = geo_data["results"][0]["longitude"]
    else:
        lat, lon = 27.7172, 85.3240
        city = "Kathmandu"

    # 2️⃣ Get weather forecast
    weather_url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        f"&hourly=temperature_2m"
        f"&daily=temperature_2m_max,temperature_2m_min"
        f"&timezone=auto"
    )

    data = requests.get(weather_url).json()

    # 3️⃣ Prepare hourly forecast
    hourly_forecast = []
    hourly_labels = []
    hourly_temps = []

    for t, temp in zip(data["hourly"]["time"][:24], data["hourly"]["temperature_2m"][:24]):
        hour_only = t.split("T")[1]  # Extract HH:MM for template
        hourly_forecast.append({"time": t, "hour_only": hour_only, "temp": temp})
        hourly_labels.append(hour_only)
        hourly_temps.append(temp)

    # 4️⃣ Selected hour details
    hour_detail = None
    if selected_hour:
        for hour in hourly_forecast:
            if hour["time"] == selected_hour:
                hour_detail = hour
                break

    context = {
        "city": city,
        "daily": data["daily"],
        "hourly_forecast": hourly_forecast,
        "hourly_labels": hourly_labels,
        "hourly_temps": hourly_temps,
        "hour_detail": hour_detail,
        "selected_hour": selected_hour,
    }

    return render(request, "dashboard.html", context)



@login_required
def profile(request):
    return render(request, "profile.html", {"user": request.user})


def user_logout(request):
    logout(request)
    return redirect("home")
