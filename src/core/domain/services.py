from __future__ import annotations

from datetime import datetime
from typing import Iterable, List, Optional
from uuid import UUID, uuid4

from core.domain.entities import Account, Task, TaskStatus, Video, VideoStatus
from core.domain.exceptions import ConflictException, NotFoundException, ValidationException
from core.ports.repositories import IAccountRepository, ITaskRepository, IVideoRepository


class VideoService:
    _allowed_transitions = {
        VideoStatus.PENDING: {VideoStatus.CRAWLING, VideoStatus.FAILED},
        VideoStatus.CRAWLING: {VideoStatus.PROCESSING, VideoStatus.FAILED},
        VideoStatus.PROCESSING: {VideoStatus.UPLOADING, VideoStatus.FAILED},
        VideoStatus.UPLOADING: {VideoStatus.PUBLISHED, VideoStatus.FAILED},
        VideoStatus.PUBLISHED: set(),
        VideoStatus.FAILED: {VideoStatus.PENDING},
    }

    def __init__(self, video_repo: IVideoRepository) -> None:
        self.video_repo = video_repo

    async def create_video(self, source_url: str) -> Video:
        if not source_url:
            raise ValidationException("source_url is required")
        video = Video(
            video_id=str(uuid4())[:8],
            source_url=source_url,
            status=VideoStatus.PENDING,
        )
        return await self.video_repo.create(video)

    async def update_status(self, video_id: UUID, new_status: VideoStatus) -> Video:
        video = await self.video_repo.get_by_id(video_id)
        if video is None:
            raise NotFoundException("video not found", {"video_id": str(video_id)})
        self._validate_transition(video.status, new_status)
        video.status = new_status
        video.updated_at = datetime.utcnow()
        return await self.video_repo.update(video)

    async def get_video(self, video_id: UUID) -> Video:
        video = await self.video_repo.get_by_id(video_id)
        if video is None:
            raise NotFoundException("video not found", {"video_id": str(video_id)})
        return video

    async def list_videos(self, status: Optional[str], limit: int) -> List[Video]:
        if status:
            return await self.video_repo.list_by_status(status, limit)
        return await self.video_repo.list_recent(limit)

    def _validate_transition(
        self, current: VideoStatus, new_status: VideoStatus
    ) -> None:
        allowed = self._allowed_transitions.get(current, set())
        if new_status not in allowed:
            raise ConflictException(
                "invalid video status transition",
                {"from": current.value, "to": new_status.value},
            )


class TaskService:
    _allowed_transitions = {
        TaskStatus.PENDING: {TaskStatus.QUEUED, TaskStatus.CANCELLED},
        TaskStatus.QUEUED: {TaskStatus.RUNNING, TaskStatus.CANCELLED, TaskStatus.FAILED},
        TaskStatus.RUNNING: {TaskStatus.COMPLETED, TaskStatus.FAILED},
        TaskStatus.COMPLETED: set(),
        TaskStatus.FAILED: {TaskStatus.QUEUED},
        TaskStatus.CANCELLED: set(),
    }

    def __init__(self, task_repo: ITaskRepository) -> None:
        self.task_repo = task_repo

    async def create_task(self, task: Task) -> Task:
        return await self.task_repo.create(task)

    async def update_status(self, task_id: UUID, new_status: TaskStatus) -> Task:
        task = await self.task_repo.get_by_id(task_id)
        if task is None:
            raise NotFoundException("task not found", {"task_id": str(task_id)})
        self._validate_transition(task.status, new_status)
        task.status = new_status
        task.updated_at = datetime.utcnow()
        if new_status == TaskStatus.RUNNING:
            task.started_at = datetime.utcnow()
        if new_status in {TaskStatus.COMPLETED, TaskStatus.FAILED}:
            task.completed_at = datetime.utcnow()
        return await self.task_repo.update(task)

    async def update_progress(self, task_id: UUID, percent: int) -> Task:
        if percent < 0 or percent > 100:
            raise ValidationException("progress must be between 0 and 100")
        task = await self.task_repo.get_by_id(task_id)
        if task is None:
            raise NotFoundException("task not found", {"task_id": str(task_id)})
        task.progress_percent = percent
        task.updated_at = datetime.utcnow()
        return await self.task_repo.update(task)

    async def register_failure(self, task_id: UUID, message: str) -> Task:
        task = await self.task_repo.get_by_id(task_id)
        if task is None:
            raise NotFoundException("task not found", {"task_id": str(task_id)})
        task.retry_count += 1
        task.error_message = message
        task.status = TaskStatus.FAILED
        task.completed_at = datetime.utcnow()
        task.updated_at = datetime.utcnow()
        return await self.task_repo.update(task)

    def _validate_transition(self, current: TaskStatus, new_status: TaskStatus) -> None:
        allowed = self._allowed_transitions.get(current, set())
        if new_status not in allowed:
            raise ConflictException(
                "invalid task status transition",
                {"from": current.value, "to": new_status.value},
            )


class AccountService:
    def __init__(self, account_repo: IAccountRepository) -> None:
        self.account_repo = account_repo

    async def ensure_can_upload(self, account_id: UUID, daily_limit: int) -> Account:
        account = await self.account_repo.get_by_id(account_id)
        if account is None:
            raise NotFoundException("account not found", {"account_id": str(account_id)})
        if account.status != "active":
            raise ConflictException("account is not active")
        if account.daily_upload_count >= daily_limit:
            raise ConflictException("daily upload limit reached")
        return account

    async def record_upload(self, account_id: UUID) -> Account:
        account = await self.account_repo.get_by_id(account_id)
        if account is None:
            raise NotFoundException("account not found", {"account_id": str(account_id)})
        account.daily_upload_count += 1
        account.last_upload_at = datetime.utcnow()
        account.updated_at = datetime.utcnow()
        return await self.account_repo.update(account)

    async def list_active(self, limit: int = 50) -> Iterable[Account]:
        return await self.account_repo.list_by_status("active", limit)
