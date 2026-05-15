from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from core.domain.entities import Account, ApiKey, AuditLog, Task, Video

class IVideoRepository(ABC):
    @abstractmethod
    async def create(self, video: Video) -> Video:
        pass
    
    @abstractmethod
    async def get_by_id(self, video_id: UUID) -> Optional[Video]:
        pass
    
    @abstractmethod
    async def get_by_video_id(self, video_id: str) -> Optional[Video]:
        pass
    
    @abstractmethod
    async def update(self, video: Video) -> Video:
        pass
    
    @abstractmethod
    async def list_by_status(self, status: str, limit: int) -> List[Video]:
        pass

    @abstractmethod
    async def list_recent(self, limit: int) -> List[Video]:
        pass


class ITaskRepository(ABC):
    @abstractmethod
    async def create(self, task: Task) -> Task:
        pass
    
    @abstractmethod
    async def update(self, task: Task) -> Task:
        pass
    
    @abstractmethod
    async def get_by_id(self, task_id: UUID) -> Optional[Task]:
        pass

    @abstractmethod
    async def list_by_batch_id(self, batch_id: UUID) -> List[Task]:
        pass


class IAccountRepository(ABC):
    @abstractmethod
    async def create(self, account: Account) -> Account:
        pass

    @abstractmethod
    async def update(self, account: Account) -> Account:
        pass

    @abstractmethod
    async def get_by_id(self, account_id: UUID) -> Optional[Account]:
        pass

    @abstractmethod
    async def get_by_name(self, name: str) -> Optional[Account]:
        pass

    @abstractmethod
    async def list_by_status(self, status: str, limit: int) -> List[Account]:
        pass


class IAuditLogRepository(ABC):
    @abstractmethod
    async def create(self, log: AuditLog) -> AuditLog:
        pass

    @abstractmethod
    async def list_by_resource(
        self, resource_type: str, resource_id: str, limit: int
    ) -> List[AuditLog]:
        pass


class IApiKeyRepository(ABC):
    @abstractmethod
    async def create(self, api_key: ApiKey) -> ApiKey:
        pass

    @abstractmethod
    async def get_by_hash(self, key_hash: str) -> Optional[ApiKey]:
        pass

    @abstractmethod
    async def revoke(self, key_id: UUID) -> None:
        pass
