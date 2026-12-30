
"""Création des comptes de démonstration et données initiales."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.constants import Role
from app.core.logging import get_logger
from app.core.security import hash_password
from app.models.user import User
from app.repositories.customer_repository import CustomerRepository
from app.repositories.user_repository import UserRepository

logger = get_logger(__name__)


DEMO_ACCOUNTS = (
    ("Administrateur", "admin@churn-demo.fr", Role.ADMIN),
    ("Analyste Données", "analyste@churn-demo.fr", Role.ANALYST),
    ("Client Démo", "client@churn-demo.fr", Role.CLIENT),
)


def seed_demo_accounts(
    db: Session,
    password: str | None = None,
) -> list[User]:
    """Crée les comptes de démonstration manquants."""

    repository = UserRepository(db)

    demo_password = password or settings.DEMO_PASSWORD

    if not demo_password:
        raise ValueError(
            "Le mot de passe des comptes de démonstration "
            "n'est pas configuré."
        )

    created: list[User] = []

    try:
        for name, email, role in DEMO_ACCOUNTS:

            existing_user = repository.get_by_email(email)

            if existing_user is not None:
                logger.info(
                    "Compte déjà existant : %s",
                    email,
                )
                continue

            user = repository.create(
                name=name,
                email=email,
                password_hash=hash_password(demo_password),
                role=role.value,
                is_active=True,
            )

            created.append(user)

            logger.info(
                "Compte de démonstration créé : %s (%s)",
                email,
                role.value,
            )

        if created:
            db.commit()
            logger.info(
                "%s compte(s) de démonstration créé(s).",
                len(created),
            )

        return created

    except Exception:
        db.rollback()
        logger.exception(
            "Erreur lors de la création des comptes de démonstration."
        )
        raise


def link_demo_client(
    db: Session,
    customer_id: str = "C0001",
) -> None:
    """Rattache le compte client de démonstration à un client existant."""

    users = UserRepository(db)
    customers = CustomerRepository(db)

    client_user = users.get_by_email(
        "client@churn-demo.fr"
    )

    if client_user is None:
        logger.warning(
            "Le compte client de démonstration n'existe pas."
        )
        return

    if customers.get_by_user_id(client_user.id) is not None:
        logger.info(
            "Le compte client est déjà rattaché."
        )
        return

    customer = customers.get_by_customer_id(customer_id)

    if customer is None:
        logger.warning(
            "Client %s introuvable pour le rattachement.",
            customer_id,
        )
        return

    try:
        customer.user_id = client_user.id
        db.commit()

        logger.info(
            "Compte client de démonstration rattaché au client %s.",
            customer_id,
        )

    except Exception:
        db.rollback()
        logger.exception(
            "Erreur lors du rattachement du compte client."
        )
        raise
