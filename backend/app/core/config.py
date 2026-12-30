
"""Configuration centrale de ChurnAI."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# ==============================================================
# Répertoire racine du backend
# ==============================================================

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Paramètres centraux de configuration de ChurnAI."""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        validate_default=True,
    )

    # ==========================================================
    # APPLICATION
    # ==========================================================

    APP_NAME: str = "ChurnAI Analytics API"
    APP_ENV: str = "development"
    DEBUG: bool = True

    API_PREFIX: str = "/api"

    # ==========================================================
    # SÉCURITÉ ET AUTHENTIFICATION
    # ==========================================================

    SECRET_KEY: str = "change-this-secret-key-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # ==========================================================
    # COMPTES DE DÉMONSTRATION
    # ==============================================================

    DEMO_PASSWORD: str = "ChurnDemo@2026"

    # ==========================================================
    # CORS
    # ==============================================================

    CORS_ORIGINS: str = (
        "http://localhost:5173,"
        "http://127.0.0.1:5173"
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """Retourne les origines CORS sous forme de liste."""

        return [
            origin.strip().rstrip("/")
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]

    # ==========================================================
    # BASE DE DONNÉES
    # ==============================================================

    DATABASE_URL: str = (
        "postgresql+psycopg2://postgres:password@localhost:5432/churnai"
    )

    # ==========================================================
    # INITIALISATION
    # ==============================================================

    AUTO_CREATE_TABLES: bool = True
    SEED_DEMO_ACCOUNTS: bool = True

    # ==========================================================
    # MACHINE LEARNING
    # ==============================================================

    MODEL_PATH: Path = BASE_DIR / "app" / "ml" / "artifacts"

    DEFAULT_MODEL: str = "C"

    ENABLE_SHAP: bool = True

    # Seuils de classification des niveaux de risque
    RISK_THRESHOLD_MEDIUM: float = 0.35
    RISK_THRESHOLD_HIGH: float = 0.65

    # ==========================================================
    # IMPORTATION DES FICHIERS
    # ==============================================================

    MAX_UPLOAD_SIZE_MB: int = 50

    @property
    def max_upload_size_bytes(self) -> int:
        """Convertit la taille maximale en octets."""

        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    # Extensions autorisées
    ALLOWED_UPLOAD_EXTENSIONS: str = ".csv"

    @property
    def allowed_upload_extensions(self) -> list[str]:
        """Retourne les extensions autorisées."""

        return [
            extension.strip().lower()
            for extension in self.ALLOWED_UPLOAD_EXTENSIONS.split(",")
            if extension.strip()
        ]

    # ==========================================================
    # RÉPERTOIRES
    # ==============================================================

    UPLOAD_DIR: Path = BASE_DIR / "uploads"

    DATASETS_PATH: Path = BASE_DIR / "uploads" / "datasets"

    EXPORT_DIR: Path = BASE_DIR / "exports"

    LOG_DIR: Path = BASE_DIR / "logs"

    @property
    def datasets_path(self) -> Path:
        """Répertoire de stockage des datasets."""

        return self.DATASETS_PATH

    # ==========================================================
    # ENVIRONNEMENT
    # ==============================================================

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"

    @property
    def is_development(self) -> bool:
        return self.APP_ENV.lower() == "development"

    # ==========================================================
    # CRÉATION AUTOMATIQUE DES RÉPERTOIRES
    # ==============================================================

    def ensure_directories(self) -> None:
        """Crée les répertoires nécessaires à l'application."""

        directories = (
            self.MODEL_PATH,
            self.UPLOAD_DIR,
            self.DATASETS_PATH,
            self.EXPORT_DIR,
            self.LOG_DIR,
        )

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)


# ==============================================================
# INSTANCE UNIQUE DE CONFIGURATION
# ==============================================================

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Retourne une instance unique des paramètres."""

    return Settings()


settings = get_settings()
