from __future__ import annotations

from typing import Iterable, Optional
from uuid import UUID

from core.domain.entities import Account
from core.domain.exceptions import ConflictException, NotFoundException, ValidationException
from core.domain.services import AccountService
from core.ports.repositories import IAccountRepository, IAuditLogRepository


class AccountManagementUseCase:
    def __init__(self, account_repo: IAccountRepository, audit_repo: IAuditLogRepository):
        self.account_repo = account_repo
        self.audit_repo = audit_repo
        self.account_service = AccountService(account_repo)

    async def create_account(
        self,
        name: str,
        profile_id: str,
        platform: str = "tiktok",
        proxy_url: Optional[str] = None,
    ) -> Account:
        if not name:
            raise ValidationException("name is required")
        if not profile_id:
            raise ValidationException("profile_id is required")
        existing = await self.account_repo.get_by_name(name)
        if existing is not None:
            raise ConflictException("account name already exists")
        account = Account(
            name=name,
            profile_id=profile_id,
            platform=platform,
            proxy_url=proxy_url,
            status="active",
        )
        return await self.account_repo.create(account)

    async def get_account(self, account_id: UUID) -> Account:
        account = await self.account_repo.get_by_id(account_id)
        if account is None:
            raise NotFoundException("account not found", {"account_id": str(account_id)})
        return account

    async def list_accounts(self, status: str = "active", limit: int = 50) -> Iterable[Account]:
        return await self.account_repo.list_by_status(status, limit)

    async def update_account(
        self,
        account_id: UUID,
        status: Optional[str] = None,
        proxy_url: Optional[str] = None,
    ) -> Account:
        account = await self.account_repo.get_by_id(account_id)
        if account is None:
            raise NotFoundException("account not found", {"account_id": str(account_id)})
        if status:
            account.status = status
        if proxy_url is not None:
            account.proxy_url = proxy_url
        return await self.account_repo.update(account)

    async def deactivate_account(self, account_id: UUID) -> Account:
        return await self.update_account(account_id, status="inactive")
