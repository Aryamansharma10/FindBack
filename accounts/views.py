
from django.contrib.auth import get_user_model
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.authtoken.models import Token

from .serializers import RegisterSerializer

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()

            token, created = Token.objects.get_or_create(
                user=user
            )

            return Response({
                "message": "Registration successful!",
                "token": token.key,
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": user.role
                }
            }, status=status.HTTP_201_CREATED)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


from django.contrib.auth import authenticate


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is None:
            return Response(
                {"error": "Invalid username or password"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        token, created = Token.objects.get_or_create(user=user)

        return Response({
            "message": "Login successful!",
            "token": token.key,
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role
            }
        }, status=status.HTTP_200_OK)

class LogoutView(APIView):
    def post(self, request):
        request.user.auth_token.delete()

        return Response({
            "message": "Logout successful!"
        }, status=status.HTTP_200_OK)

from rest_framework.permissions import IsAuthenticated
from .permissions import IsStudentOrFinder


class StudentAreaView(APIView):
    permission_classes = [IsAuthenticated, IsStudentOrFinder]

    def get(self, request):
        return Response({
            "message": "Welcome to the Student Area!",
            "username": request.user.username,
            "role": request.user.role
        })

from .permissions import IsSecurityOrAdmin


class SecurityAreaView(APIView):
    permission_classes = [IsAuthenticated, IsSecurityOrAdmin]

    def get(self, request):
        return Response({
            "message": "Welcome to the Security Staff Area!",
            "username": request.user.username,
            "role": request.user.role
        })

from .permissions import IsAdmin


class AdminAreaView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        return Response({
            "message": "Welcome to the Admin Dashboard!",
            "username": request.user.username,
            "role": request.user.role
        })
