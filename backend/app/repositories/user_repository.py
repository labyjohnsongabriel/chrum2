
"""Accès aux données des utilisateurs."""

from __future__ import annotations

from typing import Optional, Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).where(
            func.lower(User.email) == email.strip().lower()
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def list_users(
        self,
        skip: int = 0,
        limit: int = 50,
        role: str | None = None,
        search: str | None = None,
    ) -> tuple[Sequence[User], int]:

        stmt = select(User)
        count_stmt = select(func.count(User.id))

        if role:
            stmt = stmt.where(User.role == role)
            count_stmt = count_stmt.where(User.role == role)

        if search:
            pattern = f"%{search.strip().lower()}%"

            condition = (
                func.lower(User.email).like(pattern)
                | func.lower(User.name).like(pattern)
            )

            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)

        stmt = (
            stmt.order_by(User.created_at.desc())
            .offset(skip)
            .limit(limit)
        )

        users = self.db.execute(stmt).scalars().all()
        total = self.db.execute(count_stmt).scalar_one()

        return users, total

    def create(
        self,
        name: str,
        email: str,
        password_hash: str,
        role: str,
        is_active: bool = True,
    ) -> User:

        normalized_name = name.strip()
        user = User(
            name=normalized_name,
            full_name=normalized_name,
            email=email.strip().lower(),
            password_hash=password_hash,
            role=role,
            is_active=is_active,
        )

        self.db.add(user)
        self.db.flush()

        return user

    def update(self, user: User, **fields: object) -> User:
        allowed_fields = {
            "name",
            "full_name",
            "email",
            "password_hash",
            "role",
            "is_active",
        }

        for key, value in fields.items():
            if key in allowed_fields and value is not None:
                if key == "name" or key == "full_name":
                    value = str(value).strip()

                if key == "email":
                    value = str(value).lower()

                if key in {"name", "full_name"}:
                    user.name = str(value)
                    user.full_name = str(value)
                else:
                    setattr(user, key, value)

        self.db.flush()
        return user

    def delete(self, user: User) -> None:
        self.db.delete(user)
        self.db.flush()

    def count_by_role(self) -> dict[str, int]:
        stmt = (
            select(User.role, func.count(User.id))
            .group_by(User.role)
        )

        return {
            role: count
            for role, count in self.db.execute(stmt).all()
        }

    def count(self, active_only: bool = False) -> int:
        stmt = select(func.count(User.id))

        if active_only:
            stmt = stmt.where(User.is_active.is_(True))

        return self.db.execute(stmt).scalar_one()
