"""Service d'authentification."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.constants import Role
from app.core.errors import AuthError, ConflictError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginResponse, RegisterRequest
from app.services.audit_service import AuditService


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)
        self.audit = AuditService(db)

    def authenticate(self, email: str, password: str) -> User:
        """Vérifie les identifiants et retourne l'utilisateur.

        Le message d'erreur est volontairement générique pour ne pas révéler
        l'existence d'un compte.
        """
        user = self.users.get_by_email(email)

        if user is None or not verify_password(password, user.password_hash):
            self.audit.log(
                None,
                "LOGIN_FAILED",
                f"Tentative de connexion échouée : {email}",
            )
            self.db.commit()
            raise AuthError("Identifiants invalides.")

        if not user.is_active:
            self.audit.log(
                user.id,
                "LOGIN_DISABLED",
                f"Compte désactivé : {email}",
            )
            self.db.commit()
            raise AuthError(
                "Ce compte est désactivé. Contactez un administrateur."
            )

        return user

    def login(self, email: str, password: str) -> LoginResponse:
        """Authentifie l'utilisateur et génère son jeton JWT."""
        user = self.authenticate(email, password)

        token = create_access_token(
            subject=user.id,
            role=user.role,
        )

        self.audit.log(
            user.id,
            "LOGIN",
            f"Connexion réussie : {user.email}",
        )

        self.db.commit()

        return LoginResponse(
            access_token=token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user.id,
            full_name=user.name,
            email=user.email,
            role=user.role,
        )

    def register(self, payload: RegisterRequest) -> None:
        """Crée un compte public avec le rôle CLIENT uniquement."""
        if self.users.get_by_email(str(payload.email)) is not None:
            raise ConflictError("Un compte existe déjà pour cette adresse e-mail.")

        user = self.users.create(
            name=payload.full_name,
            email=str(payload.email),
            password_hash=hash_password(payload.password),
            role=Role.CLIENT.value,
            is_active=True,
        )
        self.audit.log(
            user.id,
            "USER_REGISTERED",
            "Création d'un compte client.",
        )
        self.db.commit()

    def logout(self, user: User | None) -> None:
        """Enregistre la déconnexion de l'utilisateur."""
        if user is not None:
            self.audit.log(
                user.id,
                "LOGOUT",
                f"Déconnexion : {user.email}",
            )
            self.db.commit()