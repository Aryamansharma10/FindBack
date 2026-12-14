from django.urls import path
from .views import (
    RegisterView,
    LoginView,
    LogoutView,
    StudentAreaView,
    SecurityAreaView,
    AdminAreaView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('student-area/', StudentAreaView.as_view(), name='student-area'),
    path('security-area/', SecurityAreaView.as_view(), name='security-area'),
    path('admin-area/', AdminAreaView.as_view(), name='admin-area'),
]