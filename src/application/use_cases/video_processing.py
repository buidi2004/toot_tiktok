import uuid
from dataclasses import dataclass
from typing import List, Optional
from core.domain.entities import Task, TaskStatus, Video
from core.domain.exceptions import NotFoundException
from core.domain.services import TaskService, VideoService
from core.ports.repositories import ITaskRepository, IVideoRepository
from core.ports.services import IMessageQueue


@dataclass
class SubmitVideoResult:
    video: Video
    task_id: str


class VideoProcessingUseCase:
    def __init__(
        self,
        video_repo: IVideoRepository,
        task_repo: ITaskRepository,
        queue: IMessageQueue,
    ):
        self.video_service = VideoService(video_repo)
        self.task_service = TaskService(task_repo)
        self.queue = queue

    async def submit_video(
        self,
        url: str,
        account_id: uuid.UUID,
        priority: int = 1,
        batch_id: Optional[uuid.UUID] = None,
    ) -> SubmitVideoResult:
        # Create Video entity
        video = await self.video_service.create_video(url)

        # Create Task entity
        task = Task(
            task_type="process_video",
            video_id=video.id,
            account_id=account_id if isinstance(account_id, uuid.UUID) else uuid.UUID(account_id),
            batch_id=batch_id,
            priority=priority,
            status=TaskStatus.QUEUED,
        )
        await self.task_service.create_task(task)

        queue_task_id = await self.queue.enqueue(
            "crawl_video",
            {
                "db_task_id": str(task.id),
                "video_id": str(video.id),
                "url": url,
                "account_id": str(account_id),
            },
            priority,
        )

        return SubmitVideoResult(video=video, task_id=queue_task_id)

    async def get_video(self, video_id: uuid.UUID) -> Video:
        return await self.video_service.get_video(video_id)

    async def list_videos(self, status: Optional[str], limit: int) -> List[Video]:
        return await self.video_service.list_videos(status, limit)


class BatchProcessingUseCase:
    def __init__(
        self,
        video_use_case: VideoProcessingUseCase,
        task_repo: ITaskRepository,
        chunk_size: int = 10,
    ):
        self.video_use_case = video_use_case
        self.task_repo = task_repo
        self.chunk_size = chunk_size

    async def submit_batch(
        self, urls: List[str], account_id: uuid.UUID, delay_minutes: int = 0
    ) -> dict:
        batch_id = uuid.uuid4()
        task_ids: List[str] = []
        for idx in range(0, len(urls), self.chunk_size):
            chunk = urls[idx : idx + self.chunk_size]
            for url in chunk:
                result = await self.video_use_case.submit_video(
                    url, account_id, batch_id=batch_id
                )
                task_ids.append(result.task_id)

        return {
            "batch_id": str(batch_id),
            "total_count": len(urls),
            "task_ids": task_ids,
            "chunk_size": self.chunk_size,
            "status": "submitted",
        }

    async def get_batch_status(self, batch_id: uuid.UUID) -> dict:
        tasks = await self.task_repo.list_by_batch_id(batch_id)
        if not tasks:
            raise NotFoundException("batch not found", {"batch_id": str(batch_id)})

        counts = {
            "queued": 0,
            "running": 0,
            "completed": 0,
            "failed": 0,
            "pending": 0,
        }
        for task in tasks:
            status = task.status.value if hasattr(task.status, "value") else str(task.status)
            counts.setdefault(status, 0)
            counts[status] += 1

        total = len(tasks)
        if counts.get("failed", 0) > 0:
            batch_status = "failed"
        elif counts.get("completed", 0) == total:
            batch_status = "completed"
        elif counts.get("running", 0) > 0:
            batch_status = "running"
        elif counts.get("queued", 0) > 0:
            batch_status = "queued"
        else:
            batch_status = "pending"

        return {
            "batch_id": str(batch_id),
            "total_count": total,
            "status": batch_status,
            "counts": counts,
        }
