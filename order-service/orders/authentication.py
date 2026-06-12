from rest_framework import authentication, exceptions
from rest_framework_simplejwt.tokens import AccessToken
from django.conf import settings


class JWTUser:
    def __init__(self, user_id, email, role, full_name):
        self.id = user_id
        self.user_id = user_id
        self.email = email
        self.role = role
        self.full_name = full_name
        self.is_authenticated = True
        self.is_staff = role in ["ADMIN", "STAFF"]
        self.is_superuser = role == "ADMIN"

    def __str__(self):
        return f"JWTUser(id={self.id}, email={self.email}, role={self.role})"


class JWTUserAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        header = authentication.get_authorization_header(request)
        
        if not header:
            return None
        
        try:
            header_str = header.decode("utf-8")
        except UnicodeDecodeError:
            raise exceptions.AuthenticationFailed("Invalid authorization header encoding")
        
        parts = header_str.split()
        
        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise exceptions.AuthenticationFailed("Invalid authorization header format")
        
        token = parts[1]
        
        try:
            access_token = AccessToken(token)
        except Exception as e:
            raise exceptions.AuthenticationFailed(f"Invalid token: {str(e)}")
        
        try:
            user_id = access_token.get("user_id")
            email = access_token.get("email")
            role = access_token.get("role", "CUSTOMER")
            full_name = access_token.get("full_name", "")
        except Exception as e:
            raise exceptions.AuthenticationFailed(f"Invalid token payload: {str(e)}")
        
        if not user_id:
            raise exceptions.AuthenticationFailed("Token missing user_id")
        
        user = JWTUser(
            user_id=user_id,
            email=email or "",
            role=role,
            full_name=full_name or "",
        )
        
        return (user, None)
