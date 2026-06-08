import json
from datetime import datetime

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import QueryHistory, UserProfile, Complaint
from .ai import ask_ai


# ──────────────────────────────────────────────
#  PAGE VIEWS
# ──────────────────────────────────────────────

def home(request):
    return render(request, "index.html")


def rules(request):
    return render(request, "rules.html")


def complaint(request):
    return render(request, "complaint.html")


# ──────────────────────────────────────────────
#  COMPLAINT SUBMISSION
# ──────────────────────────────────────────────

@csrf_exempt
@require_POST
def submit_complaint(request):
    try:
        data = json.loads(request.body)

        # Parse incident_date
        incident_date_str = data.get("incident_date") or ""
        try:
            incident_date = datetime.strptime(incident_date_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            incident_date = datetime.now().date()

        # Parse incident_time
        incident_time = None
        incident_time_str = data.get("incident_time") or ""
        if incident_time_str:
            for fmt in ("%H:%M:%S", "%H:%M"):
                try:
                    incident_time = datetime.strptime(incident_time_str, fmt).time()
                    break
                except (ValueError, TypeError):
                    continue

        # Generate complaint_id
        complaint_id = (data.get("complaint_id") or "").strip()
        if not complaint_id:
            count = Complaint.objects.count() + 1
            year  = datetime.now().year
            complaint_id = f"DL-{year}-{count:06d}"

        obj = Complaint.objects.create(
            complaint_id   = complaint_id,
            complaint_type = data.get("complaint_type", "against-public"),
            category       = data.get("category", ""),
            severity       = data.get("severity", "low"),
            incident_date  = incident_date,
            incident_time  = incident_time,
            state          = data.get("state", ""),
            city           = data.get("city", ""),
            landmark       = data.get("landmark", ""),
            description    = data.get("description", ""),
            witnesses      = data.get("witnesses", ""),
            authority      = data.get("authority", ""),
            vehicle_number = data.get("vehicle_number", ""),
            vehicle_type   = data.get("vehicle_type", ""),
            officer_badge  = data.get("officer_badge", ""),
            police_station = data.get("police_station", ""),
            fine_demanded  = data.get("fine_demanded", ""),
            legal_fine     = data.get("legal_fine", ""),
            footage        = data.get("footage", ""),
            ref_number     = data.get("ref_number", ""),
            is_anonymous   = bool(data.get("is_anonymous", False)),
            your_name      = data.get("your_name", ""),
            your_phone     = data.get("your_phone", ""),
            your_email     = data.get("your_email", ""),
            aadhaar_last4  = data.get("aadhaar_last4", ""),
        )
        return JsonResponse({"success": True, "complaint_id": obj.complaint_id})

    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Invalid JSON."}, status=400)
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


# ──────────────────────────────────────────────
#  AI ENDPOINT
# ──────────────────────────────────────────────

@csrf_exempt
def ai_response(request):
    if request.method != "POST":
        return JsonResponse({"reply": "Method not allowed."}, status=405)

    try:
        data         = json.loads(request.body)
        user_message = (data.get("message") or "").strip()
        language     = data.get("language", "en-US")

        if not user_message:
            return JsonResponse({"reply": "Please ask a question."})

        reply = ask_ai(user_message)

        if request.user.is_authenticated:
            QueryHistory.objects.create(
                user=request.user,
                question=user_message,
                answer=reply,
                language=language,
            )

        return JsonResponse({"reply": reply})

    except json.JSONDecodeError:
        return JsonResponse({"reply": "Bad request format."}, status=400)
    except Exception as e:
        return JsonResponse({"reply": f"Server error: {str(e)}"}, status=500)


# ──────────────────────────────────────────────
#  ACCOUNT — SIGN UP
# ──────────────────────────────────────────────

@csrf_exempt
@require_POST
def signup_view(request):
    try:
        data     = json.loads(request.body)
        name     = (data.get("name") or "").strip()
        email    = (data.get("email") or "").strip().lower()
        phone    = (data.get("phone") or "").strip()
        password = data.get("password") or ""

        if not all([name, email, phone, password]):
            return JsonResponse({"success": False, "error": "All fields are required."})

        if len(password) < 8:
            return JsonResponse({"success": False, "error": "Password must be at least 8 characters."})

        if User.objects.filter(email=email).exists():
            return JsonResponse({"success": False, "error": "An account with this email already exists."})

        parts = name.split()
        first = parts[0]
        last  = " ".join(parts[1:]) if len(parts) > 1 else ""

        user = User.objects.create_user(
            username   = email,
            email      = email,
            password   = password,
            first_name = first,
            last_name  = last,
        )
        UserProfile.objects.create(user=user, phone=phone)
        login(request, user)

        return JsonResponse({
            "success": True,
            "message": f"Welcome, {first}! Your account is ready.",
            "name": first,
        })

    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Invalid JSON."}, status=400)
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


# ──────────────────────────────────────────────
#  ACCOUNT — LOGIN
# ──────────────────────────────────────────────

@csrf_exempt
@require_POST
def login_view(request):
    try:
        data     = json.loads(request.body)
        email    = (data.get("email") or "").strip().lower()
        password = data.get("password") or ""

        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            return JsonResponse({
                "success": True,
                "message": f"Welcome back, {user.first_name}!",
                "name": user.first_name,
            })

        return JsonResponse({"success": False, "error": "Invalid email or password."})

    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Invalid JSON."}, status=400)
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


# ──────────────────────────────────────────────
#  ACCOUNT — LOGOUT
# ──────────────────────────────────────────────

def logout_view(request):
    logout(request)
    return redirect("/")


# ──────────────────────────────────────────────
#  DASHBOARD
# ──────────────────────────────────────────────

@login_required(login_url="/")
def dashboard_view(request):
    queries = QueryHistory.objects.filter(user=request.user)[:50]
    return render(request, "dashboard.html", {
        "user":    request.user,
        "queries": queries,
    })


# ──────────────────────────────────────────────
#  AUTH STATUS
# ──────────────────────────────────────────────

def auth_status(request):
    if request.user.is_authenticated:
        return JsonResponse({
            "logged_in": True,
            "name":  request.user.first_name,
            "email": request.user.email,
        })
    return JsonResponse({"logged_in": False})