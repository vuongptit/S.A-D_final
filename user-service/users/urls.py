from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    AddressDetailView,
    AddressListCreateView,
    AddressSetDefaultView,
    InternalAIUserExportView,
    LoginView,
    MeView,
    ProfileUpdateView,
    RegisterView,
)

urlpatterns = [
    path("register", RegisterView.as_view()),
    path("login", LoginView.as_view()),
    path("refresh", TokenRefreshView.as_view()),
    path("me", MeView.as_view()),
    path("profile", ProfileUpdateView.as_view()),
    path("addresses", AddressListCreateView.as_view()),
    path("addresses/<int:pk>", AddressDetailView.as_view()),
    path("addresses/<int:pk>/set-default", AddressSetDefaultView.as_view()),
    path("internal/ai-users", InternalAIUserExportView.as_view()),
]
