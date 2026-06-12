from dataclasses import dataclass

from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import AccessToken


@dataclass
class LightweightUser:
    id: int | None
    email: str | None
    role: str | None
    full_name: str | None

    @property
    def is_authenticated(self):
        return True

    @property
    def is_staff(self):
        return self.role in {"ADMIN", "STAFF"}

    @property
    def is_superuser(self):
        return self.role == "ADMIN"


class JWTUserAuthentication(BaseAuthentication):
    def authenticate(self, request):
        auth_header = get_authorization_header(request).split()
        if not auth_header:
            return None

        if auth_header[0].lower() != b"bearer":
            return None

        if len(auth_header) != 2:
            raise AuthenticationFailed("Invalid Authorization header.")

        raw_token = auth_header[1].decode("utf-8")
        try:
            token = AccessToken(raw_token)
        except (InvalidToken, TokenError) as exc:
            raise AuthenticationFailed("Invalid token.") from exc

        payload = token.payload
        user = LightweightUser(
            id=payload.get("user_id") or payload.get("id"),
            email=payload.get("email"),
            role=payload.get("role"),
            full_name=payload.get("full_name"),
        )
        return (user, token)
