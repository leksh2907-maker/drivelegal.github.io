"""
URL configuration for projectroad project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from drivelegal.views import (
    home, rules, ai_response,
    complaint, submit_complaint,          # ← add submit_complaint
    signup_view, login_view, logout_view,
    dashboard_view, auth_status,
)

urlpatterns = [
    path('admin/',            admin.site.urls),
    path('',                  home),
    path('rules/',            rules),
    path('complaint/',        complaint),
    path('submit-complaint/', submit_complaint),   # ← new
    path('ai/',               ai_response),
    path('signup/',           signup_view),
    path('login/',            login_view),
    path('logout/',           logout_view),
    path('dashboard/',        dashboard_view),
    path('auth-status/',      auth_status),
]
