"""Routes d'authentification."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest, UserResponse
from app.schemas.common import Message
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/login", response_model=LoginResponse, summary="Connexion")
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """Authentifie un utilisateur et retourne un jeton JWT."""
    return AuthService(db).login(
        str(payload.email),
        payload.password,
    )


@router.post(
    "/register",
    response_model=Message,
    status_code=201,
    summary="Créer un compte client",
)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
) -> Message:
    """Crée un compte client sans permettre l'attribution d'un rôle privilégié."""
    AuthService(db).register(payload)
    return Message(detail="Compte créé. Vous pouvez maintenant vous connecter.")


@router.post("/logout", response_model=Message, summary="Déconnexion")
def logout(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Message:
    """Journalise la déconnexion."""
    AuthService(db).logout(user)
    return Message(detail="Déconnexion réussie.")


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Profil courant",
)
def read_current_user(
    user: User = Depends(get_current_user),
) -> UserResponse:
    """Retourne le profil de l'utilisateur authentifié."""
    return UserResponse.model_validate(user)