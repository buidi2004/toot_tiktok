from __future__ import annotations

from core.ports.services import IMessageQueue
class CeleryMessageQueue(IMessageQueue):
    async def enqueue(self, task_type: str, payload: dict, priority: int) -> str:
        from infrastructure.queue.tasks import enqueue_video_pipeline
        
        if task_type != "crawl_video":
            raise ValueError(f"Unsupported task type: {task_type}")
        result = enqueue_video_pipeline(
            payload["video_id"],
            payload["url"],
            payload["account_id"],
            payload.get("db_task_id"),
            priority=priority,
        )
        return result.id
