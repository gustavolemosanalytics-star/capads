"""Servico de encriptacao/decriptacao de tokens com Fernet."""

from cryptography.fernet import Fernet, InvalidToken

from app.config import get_settings
from app.utils.logger import logger

settings = get_settings()


def _get_fernet() -> Fernet:
    """Retorna instancia do Fernet com a chave de encriptacao."""
    if not settings.ENCRYPTION_KEY:
        raise ValueError(
            "ENCRYPTION_KEY nao configurada. "
            "Gere uma com: python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\""
        )
    return Fernet(settings.ENCRYPTION_KEY.encode())


def encrypt_token(plain_token: str) -> str:
    """Encripta um token em texto plano e retorna a string encriptada."""
    fernet = _get_fernet()
    encrypted = fernet.encrypt(plain_token.encode())
    logger.info("Token encriptado com sucesso")
    return encrypted.decode()


def decrypt_token(encrypted_token: str) -> str:
    """Decripta um token encriptado e retorna o texto plano."""
    fernet = _get_fernet()
    try:
        decrypted = fernet.decrypt(encrypted_token.encode())
        return decrypted.decode()
    except InvalidToken:
        logger.error("Falha ao decriptar token — token invalido ou chave incorreta")
        raise ValueError("Token invalido ou chave de encriptacao incorreta")
