import os
import platform
import subprocess
import sys
import json
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from dashboard import scraper
from dashboard.scraper import Scraper





# --- Pause/Resume Logic ---



@csrf_exempt
def toggle_pause(request):
    global scraper_instance
    if request.method == 'POST' and scraper_instance:
        if scraper_instance.is_paused:
            scraper_instance.resume()
        else:
            scraper_instance.pause()
        return JsonResponse({'status': 'toggled'})
    return JsonResponse({'status': 'error'})




scraper_instance = None
log_file_path = os.path.join(os.path.dirname(__file__), 'scraper_log.txt')
scraper_instance = None  # Global instance to manage quitting driver

# --- Utility ---
def safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0

@csrf_exempt
def run_scraper(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)

            # ✅ Print each input field just to verify it's reaching the backend
            print("🎯 Received Input Check:")
            print("facebookbashUrl:", data.get("facebookbashUrl"), flush=True)
            print("max_listeners:", data.get("max_listeners"), flush=True)
            print("required_emails:", data.get("required_emails"), flush=True)
            print("required_artists:", data.get("required_artists"), flush=True)
            print("spotifybashUrl:", data.get("spotifybashUrl"), flush=True)
            return JsonResponse({'status': 'success', 'message': 'Inputs received and printed in terminal.'})

        except Exception as e:
            print("❌ Error parsing inputs:", str(e))
            return JsonResponse({'status': 'error', 'message': str(e)})

    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)



# @csrf_exempt
# def run_scraper(request):
#     global scraper_instance
#     if request.method == 'POST':
#         try:
#             data = json.loads(request.body)
#             print("📥 Full dashboard POST payload:", data)


#             with open(log_file_path, "w") as f:
#                 f.write("Starting scraper...\n")
#             selected_year = int(data.get("selected_year", 2020))  # default to 2020
#             scraper_instance = Scraper(
#                 max_listeners=safe_int(data.get("max_listeners")),
#                 required_emails=safe_int(data.get("required_emails")),
#                 required_artists=safe_int(data.get("required_artists")),
#                 spotifybashUrl=data.get("spotifybashUrl", ""),
#                 facebookbashUrl=data.get("facebookbashUrl", ""),
#             )
#             scraper_instance.chromedriver()
#             scraper_instance.automation(minimum_latest_release_date=selected_year)
#             # Log: Chrome launch success
#             with open(log_file_path, "a") as f:
#                 f.write("Chrome launched successfully\n")

#             # Continue task (YouTube or real scraping logic)
#             scraper_instance.automation()

#             return JsonResponse({'status': 'success', 'message': 'Driver started'})

#         except Exception as e:
#             with open(log_file_path, "a") as f:
#                 f.write(f"Error: {str(e)}\n")
#             return JsonResponse({'status': 'error', 'message': str(e)})

#     return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)
@csrf_exempt
def start_automation(request):
    global scraper_instance
    if request.method == 'POST':
        try:
            if scraper_instance:
                scraper_instance.automation()
                return JsonResponse({'status': 'success', 'message': 'Automation complete'})
            else:
                return JsonResponse({'status': 'error', 'message': 'Driver not initialized'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid method'}, status=405)

@csrf_exempt
def quit_scraper(request):
    global scraper_instance
    if request.method == 'POST':
        try:
            if scraper_instance and scraper_instance.driver:
                scraper_instance.driver.quit()
                scraper_instance = None
                with open(log_file_path, "w") as f:
                    f.write("Chrome is quit\n")
                return JsonResponse({'status': 'success', 'message': 'Chrome is quit'})
            else:
                return JsonResponse({'status': 'error', 'message': 'No Chrome driver running.'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})

    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)


def get_scraper_logs(request):
    if os.path.exists(log_file_path):
        with open(log_file_path, "r") as f:
            return JsonResponse({'logs': f.readlines()})
    return JsonResponse({'logs': []})


@csrf_exempt
def reset_database(request):
    if request.method == 'POST':
        try:
            # Placeholder for DB logic
            return JsonResponse({'status': 'success', 'message': 'Database has been reset.'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=405)


@csrf_exempt
def launch_chrome(request):
    if request.method == 'POST':
        try:
            system = platform.system()
            if system == 'Windows':
                subprocess.Popen(['start', 'chrome'], shell=True)
            elif system == 'Darwin':
                subprocess.Popen(['open', '-a', 'Google Chrome'])
            elif system == 'Linux':
                subprocess.Popen(['google-chrome'])
            else:
                return JsonResponse({'status': 'error', 'message': 'Unsupported OS'})
            return JsonResponse({'status': 'success'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)


# ----------------------------
# Export Endpoints
# ----------------------------
def export_csv(request):
    return HttpResponse("CSV exported successfully!", content_type='text/plain')


def export_xlsx(request):
    return HttpResponse("XLSX exported successfully!", content_type='text/plain')


# ----------------------------
# Auth & Page Rendering
# ----------------------------
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username').strip()
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('index')
        else:
            messages.error(request, '❌ Invalid username or password.')
    return render(request, 'dashboard/login.html')


@login_required
def index(request):
    return render(request, 'dashboard/index.html', {'username': request.user.username})


def user_logout(request):
    logout(request)
    return redirect('login')


def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username').strip()
        email = request.POST.get('email').strip()
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, '❌ Passwords do not match.')
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, '❌ Username already taken.')
            return redirect('signup')

        if User.objects.filter(email=email).exists():
            messages.error(request, '❌ Email already registered.')
            return redirect('signup')

        user = User.objects.create_user(username=username, email=email, password=password1)
        user.save()
        messages.success(request, '✅ Account created. Please log in.')
        return redirect('login')

    return render(request, 'dashboard/signup.html')
