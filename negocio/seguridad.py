import hashlib
import hmac
import secrets


ITERACIONES = 600_000


def crear_hash(password: str) -> str:
    if not isinstance(password, str) or len(password) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")

    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), ITERACIONES
    )
    return f"{salt}${digest.hex()}"


def verificar_password(password: str, hash_guardado: str) -> bool:
    try:
        salt, digest_hex = hash_guardado.split("$", 1)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt.encode("utf-8"), ITERACIONES
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (AttributeError, ValueError):
        return False
