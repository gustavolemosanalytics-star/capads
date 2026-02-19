"""Endpoints de contas de anuncios Meta conectadas."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.ad_account import AdAccount
from app.schemas.schemas import AdAccountResponse, MetaPageResponse
from app.services import meta_service
from app.services.crypto import decrypt_token
from app.utils.logger import logger

router = APIRouter()


@router.get("/", response_model=list[AdAccountResponse])
async def list_accounts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[AdAccountResponse]:
    """Lista todas as contas de anuncios conectadas do usuario."""
    result = await db.execute(
        select(AdAccount).where(
            AdAccount.user_id == current_user.id,
            AdAccount.is_active == True,
        )
    )
    accounts = result.scalars().all()
    return [AdAccountResponse.model_validate(a) for a in accounts]


@router.get("/{account_id}/pages", response_model=list[MetaPageResponse])
async def list_pages(
    account_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[MetaPageResponse]:
    """Lista as paginas do Facebook vinculadas a uma conta de anuncios."""
    result = await db.execute(
        select(AdAccount).where(
            AdAccount.id == account_id,
            AdAccount.user_id == current_user.id,
        )
    )
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conta nao encontrada")

    # Decriptar token e buscar paginas no Meta
    access_token = decrypt_token(account.access_token_encrypted)
    pages = await meta_service.list_pages(access_token)

    logger.info("Paginas listadas para conta %s: %d paginas", account_id, len(pages))
    return [
        MetaPageResponse(
            id=p["id"],
            name=p["name"],
            access_token=p.get("access_token"),
        )
        for p in pages
    ]


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def disconnect_account(
    account_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Desconecta (desativa) uma conta de anuncios."""
    result = await db.execute(
        select(AdAccount).where(
            AdAccount.id == account_id,
            AdAccount.user_id == current_user.id,
        )
    )
    account = result.scalar_one_or_none()
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conta nao encontrada")

    account.is_active = False
    logger.info("Conta desconectada: %s", account_id)
