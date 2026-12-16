"""Servicio determinista de seudonimización criptográfica (LOPDP Ecuador).

Calcula:
    student_hash = SHA-256(f"{salt}:{email.strip().lower()}")

Nunca almacena ni expone correos electrónicos, nombres ni cédulas.
"""

from __future__ import annotations

import hashlib
import re

_EMAIL_REGEX = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$")


class Pseudonymizer:
    """Seudonimizador irreversible basado en SHA-256 con salt institucional."""

    def __init__(self, salt: str, institutional_domain: str = "@epn.edu.ec") -> None:
        cleaned_salt = (salt or "").strip()
        if len(cleaned_salt) < 16:
            raise ValueError(
                "PSEUDONYMIZATION_SALT debe tener al menos 16 caracteres (se recomiendan >= 32)."
            )
        self._salt = cleaned_salt
        self._domain = institutional_domain.strip().lower()

    @property
    def institutional_domain(self) -> str:
        return self._domain

    def normalize_email(self, raw_email: object) -> str:
        """Normaliza el correo eliminando espacios y pasando a minúsculas."""
        if raw_email is None:
            return ""
        text = str(raw_email).strip().lower()
        if text in ("nan", "none", "null"):
            return ""
        return text

    def is_valid_institutional_email(self, raw_email: object) -> bool:
        """Valida sintaxis de correo y pertenencia al dominio institucional EPN."""
        email = self.normalize_email(raw_email)
        if not email or not _EMAIL_REGEX.match(email):
            return False
        return email.endswith(self._domain)

    def hash_identifier(self, raw_email: object) -> str:
        """Genera un identificador SHA-256 de 64 caracteres hexadecimales."""
        email = self.normalize_email(raw_email)
        if not email:
            raise ValueError("No se puede seudonimizar un identificador vacío.")
        payload = f"{self._salt}:{email}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()
