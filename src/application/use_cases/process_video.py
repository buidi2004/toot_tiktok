from __future__ import annotations

import uuid
from typing import Optional

from core.domain.entities import TaskStatus, VideoStatus
from core.domain.services import TaskService, VideoService
from core.ports.repositories import ITaskRepository, IVideoRepository


class ProcessVideoUseCase:
    def __init__(self, video_repo: IVideoRepository, task_repo: ITaskRepository):
        self.video_service = VideoService(video_repo)
        self.task_service = TaskService(task_repo)

    async def start(self, task_id: uuid.UUID, video_id: uuid.UUID) -> None:
        await self.task_service.update_status(task_id, TaskStatus.RUNNING)
        await self.video_service.update_status(video_id, VideoStatus.CRAWLING)

    async def mark_processing(self, video_id: uuid.UUID) -> None:
        await self.video_service.update_status(video_id, VideoStatus.PROCESSING)

    async def mark_uploading(self, video_id: uuid.UUID) -> None:
        await self.video_service.update_status(video_id, VideoStatus.UPLOADING)

    async def complete(self, task_id: uuid.UUID, video_id: uuid.UUID) -> None:
        await self.task_service.update_status(task_id, TaskStatus.COMPLETED)
        await self.video_service.update_status(video_id, VideoStatus.PUBLISHED)

    async def fail(
        self,
        task_id: uuid.UUID,
        video_id: uuid.UUID,
        message: str,
        retry: bool = False,
    ) -> None:
        await self.task_service.register_failure(task_id, message)
        await self.video_service.update_status(video_id, VideoStatus.FAILED)
        if retry:
            await self.task_service.update_status(task_id, TaskStatus.QUEUED)
