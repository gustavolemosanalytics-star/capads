"""Endpoints de autenticacao e OAuth Meta."""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from passlib.context import CryptContext
from jose import jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.ad_account import AdAccount
from app.schemas.schemas import (
    LoginRequest,
    TokenResponse,
    UserCreate,
    UserResponse,
)
from app.services import meta_service
from app.services.crypto import encrypt_token
from app.utils.logger import logger

router = APIRouter()
settings = get_settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _create_access_token(user_id: str) -> str:
    """Cria um token JWT para o usuario."""
    from datetime import datetime, timezone

    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": user_id, "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    data: UserCreate,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Registra um novo usuario e retorna o token JWT."""
    # Verificar se email ja existe
    result = await db.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email ja cadastrado",
        )

    # Criar usuario
    user = User(
        email=data.email,
        hashed_password=pwd_context.hash(data.password),
        full_name=data.full_name,
    )
    db.add(user)
    await db.flush()

    token = _create_access_token(str(user.id))
    logger.info("Usuario registrado: %s", user.email)

    return TokenResponse(access_token=token)


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    """Autentica o usuario e retorna o token JWT."""
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()

    if not user or not pwd_context.verify(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario inativo",
        )

    token = _create_access_token(str(user.id))
    logger.info("Login realizado: %s", user.email)

    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """Retorna os dados do usuario autenticado."""
    return UserResponse.model_validate(current_user)


@router.get("/meta/authorize")
async def meta_authorize(
    current_user: User = Depends(get_current_user),
) -> RedirectResponse:
    """Redireciona o usuario para o OAuth do Facebook."""
    oauth_url = meta_service.get_oauth_url(state=str(current_user.id))
    logger.info("Redirecionando para OAuth Meta: user=%s", current_user.email)
    return RedirectResponse(url=oauth_url)


@router.get("/meta/callback")
async def meta_callback(
    code: str,
    state: str = "",
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Callback do OAuth Meta — troca code por token e salva a conta de anuncios."""
    # Trocar code por token de curta duracao
    token_data = await meta_service.exchange_code_for_token(code)
    short_token = token_data["access_token"]

    # Trocar por token de longa duracao (60 dias)
    long_lived_data = await meta_service.exchange_for_long_lived_token(short_token)
    long_lived_token = long_lived_data["access_token"]

    # Listar contas de anuncios
    ad_accounts = await meta_service.list_ad_accounts(long_lived_token)

    # Listar paginas
    pages = await meta_service.list_pages(long_lived_token)

    # Salvar cada conta de anuncios
    saved_accounts = []
    for account in ad_accounts:
        account_id = account["id"].replace("act_", "")

        # Verificar se ja existe
        result = await db.execute(
            select(AdAccount).where(
                AdAccount.user_id == state,
                AdAccount.platform == "meta",
                AdAccount.platform_account_id == account_id,
            )
        )
        existing = result.scalar_one_or_none()

        if existing:
            # Atualizar token
            existing.access_token_encrypted = encrypt_token(long_lived_token)
            existing.account_name = account.get("name", "")
            saved_accounts.append(existing)
        else:
            # Criar nova conta
            new_account = AdAccount(
                user_id=state,
                platform="meta",
                platform_account_id=account_id,
                account_name=account.get("name", ""),
                access_token_encrypted=encrypt_token(long_lived_token),
            )

            # Associar a primeira pagina se existir
            if pages:
                new_account.page_id = pages[0]["id"]
                page_token = pages[0].get("access_token", "")
                if page_token:
                    new_account.page_access_token_encrypted = encrypt_token(page_token)

            db.add(new_account)
            saved_accounts.append(new_account)

    await db.flush()

    logger.info("OAuth Meta concluido: %d contas salvas", len(saved_accounts))

    # Redirecionar para o frontend
    redirect_url = f"{settings.FRONTEND_URL}/settings?meta_connected=true"
    return {"message": "Conta Meta conectada com sucesso", "redirect_url": redirect_url}
