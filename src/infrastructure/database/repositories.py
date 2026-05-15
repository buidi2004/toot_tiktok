from typing import List, Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update

from core.domain.entities import Account, ApiKey, AuditLog, Task, TaskStatus, Video, VideoStatus
from core.ports.repositories import (
    IAccountRepository,
    IApiKeyRepository,
    IAuditLogRepository,
    ITaskRepository,
    IVideoRepository,
)
from infrastructure.database.models import (
    AccountModel,
    ApiKeyModel,
    AuditLogModel,
    TaskModel,
    VideoModel,
)

class VideoRepository(IVideoRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, model: VideoModel) -> Video:
        return Video(
            id=model.id,
            video_id=model.video_id,
            source_url=model.source_url,
            title=model.title,
            original_caption=model.original_caption,
            translated_caption=model.translated_caption,
            headline=model.headline,
            duration_seconds=model.duration_seconds,
            file_size_bytes=model.file_size_bytes,
            raw_file_path=model.raw_file_path,
            processed_file_path=model.processed_file_path,
            status=VideoStatus(model.status),
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def _to_model(self, entity: Video) -> VideoModel:
        status = entity.status.value if isinstance(entity.status, VideoStatus) else entity.status
        return VideoModel(
            id=entity.id,
            video_id=entity.video_id,
            source_url=entity.source_url,
            title=entity.title,
            original_caption=entity.original_caption,
            translated_caption=entity.translated_caption,
            headline=entity.headline,
            duration_seconds=entity.duration_seconds,
            file_size_bytes=entity.file_size_bytes,
            raw_file_path=entity.raw_file_path,
            processed_file_path=entity.processed_file_path,
            status=status,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

    async def create(self, video: Video) -> Video:
        model = self._to_model(video)
        self.session.add(model)
        await self.session.flush()
        return self._to_domain(model)

    async def get_by_id(self, video_id: UUID) -> Optional[Video]:
        result = await self.session.execute(select(VideoModel).where(VideoModel.id == video_id))
        model = result.scalars().first()
        return self._to_domain(model) if model else None

    async def get_by_video_id(self, video_id: str) -> Optional[Video]:
        result = await self.session.execute(select(VideoModel).where(VideoModel.video_id == video_id))
        model = result.scalars().first()
        return self._to_domain(model) if model else None

    async def update(self, video: Video) -> Video:
        model = self._to_model(video)
        await self.session.merge(model)
        await self.session.flush()
        return video

    async def list_by_status(self, status: str, limit: int = 10) -> List[Video]:
        value = status.value if isinstance(status, VideoStatus) else status
        result = await self.session.execute(select(VideoModel).where(VideoModel.status == value).limit(limit))
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]

    async def list_recent(self, limit: int) -> List[Video]:
        result = await self.session.execute(
            select(VideoModel).order_by(VideoModel.created_at.desc()).limit(limit)
        )
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]


class TaskRepository(ITaskRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, model: TaskModel) -> Task:
        return Task(
            id=model.id,
            task_type=model.task_type,
            video_id=model.video_id,
            account_id=model.account_id,
            batch_id=model.batch_id,
            status=TaskStatus(model.status),
            priority=model.priority,
            progress_percent=model.progress_percent,
            retry_count=model.retry_count,
            max_retries=model.max_retries,
            error_message=model.error_message,
            started_at=model.started_at,
            completed_at=model.completed_at,
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def _to_model(self, entity: Task) -> TaskModel:
        status = entity.status.value if isinstance(entity.status, TaskStatus) else entity.status
        return TaskModel(
            id=entity.id,
            task_type=entity.task_type,
            video_id=entity.video_id,
            account_id=entity.account_id,
            batch_id=entity.batch_id,
            status=status,
            priority=entity.priority,
            progress_percent=entity.progress_percent,
            retry_count=entity.retry_count,
            max_retries=entity.max_retries,
            error_message=entity.error_message,
            started_at=entity.started_at,
            completed_at=entity.completed_at,
            created_at=entity.created_at,
            updated_at=entity.updated_at
        )

    async def create(self, task: Task) -> Task:
        model = self._to_model(task)
        self.session.add(model)
        await self.session.flush()
        return self._to_domain(model)

    async def get_by_id(self, task_id: UUID) -> Optional[Task]:
        result = await self.session.execute(select(TaskModel).where(TaskModel.id == task_id))
        model = result.scalars().first()
        return self._to_domain(model) if model else None

    async def update(self, task: Task) -> Task:
        model = self._to_model(task)
        await self.session.merge(model)
        await self.session.flush()
        return task

    async def list_by_batch_id(self, batch_id: UUID) -> List[Task]:
        result = await self.session.execute(
            select(TaskModel).where(TaskModel.batch_id == batch_id)
        )
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]


class AccountRepository(IAccountRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, model: AccountModel) -> Account:
        return Account(
            id=model.id,
            name=model.name,
            profile_id=model.profile_id,
            platform=model.platform,
            proxy_url=model.proxy_url,
            status=model.status,
            daily_upload_count=model.daily_upload_count,
            last_upload_at=model.last_upload_at,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def _to_model(self, entity: Account) -> AccountModel:
        return AccountModel(
            id=entity.id,
            name=entity.name,
            profile_id=entity.profile_id,
            platform=entity.platform,
            proxy_url=entity.proxy_url,
            status=entity.status,
            daily_upload_count=entity.daily_upload_count,
            last_upload_at=entity.last_upload_at,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    async def create(self, account: Account) -> Account:
        model = self._to_model(account)
        self.session.add(model)
        await self.session.flush()
        return self._to_domain(model)

    async def update(self, account: Account) -> Account:
        model = self._to_model(account)
        await self.session.merge(model)
        await self.session.flush()
        return account

    async def get_by_id(self, account_id: UUID) -> Optional[Account]:
        result = await self.session.execute(
            select(AccountModel).where(AccountModel.id == account_id)
        )
        model = result.scalars().first()
        return self._to_domain(model) if model else None

    async def get_by_name(self, name: str) -> Optional[Account]:
        result = await self.session.execute(
            select(AccountModel).where(AccountModel.name == name)
        )
        model = result.scalars().first()
        return self._to_domain(model) if model else None

    async def list_by_status(self, status: str, limit: int) -> List[Account]:
        result = await self.session.execute(
            select(AccountModel).where(AccountModel.status == status).limit(limit)
        )
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]


class AuditLogRepository(IAuditLogRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, model: AuditLogModel) -> AuditLog:
        return AuditLog(
            id=model.id,
            user_id=model.user_id,
            api_key_id=model.api_key_id,
            action=model.action,
            resource_type=model.resource_type,
            resource_id=model.resource_id,
            old_value=model.old_value,
            new_value=model.new_value,
            ip_address=model.ip_address,
            signature=model.signature,
            created_at=model.created_at,
        )

    def _to_model(self, entity: AuditLog) -> AuditLogModel:
        return AuditLogModel(
            id=entity.id,
            user_id=entity.user_id,
            api_key_id=entity.api_key_id,
            action=entity.action,
            resource_type=entity.resource_type,
            resource_id=entity.resource_id,
            old_value=entity.old_value,
            new_value=entity.new_value,
            ip_address=entity.ip_address,
            signature=entity.signature,
            created_at=entity.created_at,
        )

    async def create(self, log: AuditLog) -> AuditLog:
        model = self._to_model(log)
        self.session.add(model)
        await self.session.flush()
        return self._to_domain(model)

    async def list_by_resource(
        self, resource_type: str, resource_id: str, limit: int
    ) -> List[AuditLog]:
        result = await self.session.execute(
            select(AuditLogModel)
            .where(AuditLogModel.resource_type == resource_type)
            .where(AuditLogModel.resource_id == resource_id)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._to_domain(m) for m in models]


class ApiKeyRepository(IApiKeyRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, model: ApiKeyModel) -> ApiKey:
        return ApiKey(
            id=model.id,
            key_hash=model.key_hash,
            name=model.name,
            rate_limit_per_minute=model.rate_limit_per_minute,
            expires_at=model.expires_at,
            revoked=model.revoked,
            created_at=model.created_at,
        )

    def _to_model(self, entity: ApiKey) -> ApiKeyModel:
        return ApiKeyModel(
            id=entity.id,
            key_hash=entity.key_hash,
            name=entity.name,
            rate_limit_per_minute=entity.rate_limit_per_minute,
            expires_at=entity.expires_at,
            revoked=entity.revoked,
            created_at=entity.created_at,
        )

    async def create(self, api_key: ApiKey) -> ApiKey:
        model = self._to_model(api_key)
        self.session.add(model)
        await self.session.flush()
        return self._to_domain(model)

    async def get_by_hash(self, key_hash: str) -> Optional[ApiKey]:
        result = await self.session.execute(
            select(ApiKeyModel).where(ApiKeyModel.key_hash == key_hash)
        )
        model = result.scalars().first()
        return self._to_domain(model) if model else None

    async def revoke(self, key_id: UUID) -> None:
        await self.session.execute(
            update(ApiKeyModel)
            .where(ApiKeyModel.id == key_id)
            .values(revoked=True)
        )
        await self.session.flush()
