from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from pydantic import BaseModel, Field
import uuid

from dependency_injector.wiring import Provide, inject

from application.container import Container
from application.use_cases.account_management import AccountManagementUseCase
from application.use_cases.video_processing import BatchProcessingUseCase, VideoProcessingUseCase
from infrastructure.database.repositories import AccountRepository, TaskRepository, VideoRepository
from infrastructure.queue.message_queue import CeleryMessageQueue
from presentation.api.dependencies import enforce_rate_limit, get_db_session


api_router = APIRouter(prefix="/api/v1", dependencies=[Depends(enforce_rate_limit)])


# ---------------------------------------------------------------------------
# Dependency Injection
# ---------------------------------------------------------------------------

@api_router.get("/videos", status_code=200)
@inject
async def list_videos(
    status: Optional[str] = None,
    limit: int = 10,
    use_case: VideoProcessingUseCase = Depends(Provide[Container.video_processing_use_case]),
):
    try:
        videos = await use_case.list_videos(status, limit)
        return [
            {
                "id": str(video.id),
                "video_id": video.video_id,
                "status": video.status.value,
                "source_url": video.source_url,
            }
            for video in videos
        ]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------

class VideoSubmitRequest(BaseModel):
    url: str
    account_id: uuid.UUID
    priority: int = 1


class BatchSubmitRequest(BaseModel):
    urls: List[str] = Field(..., max_length=100)
    account_id: uuid.UUID
    delay_minutes: int = 0


class AccountCreateRequest(BaseModel):
    name: str
    profile_id: str
    platform: str = "tiktok"
    proxy_url: Optional[str] = None


class AccountUpdateRequest(BaseModel):
    status: Optional[str] = None
    proxy_url: Optional[str] = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@api_router.post("/videos", status_code=201)
@inject
async def submit_video(
    request: VideoSubmitRequest,
    use_case: VideoProcessingUseCase = Depends(Provide[Container.video_processing_use_case]),
):
    try:
        result = await use_case.submit_video(
            request.url, request.account_id, request.priority
        )
        return {
            "id": str(result.video.id),
            "video_id": result.video.video_id,
            "status": result.video.status.value,
            "queue_task_id": result.task_id,
            "message": "Video submitted successfully",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# list_videos was moved up to Injection section to fix duplication


@api_router.get("/videos/{video_id}")
@inject
async def get_video(
    video_id: uuid.UUID,
    use_case: VideoProcessingUseCase = Depends(Provide[Container.video_processing_use_case]),
):
    try:
        video = await use_case.get_video(video_id)
        return {
            "id": str(video.id),
            "video_id": video.video_id,
            "status": video.status.value,
            "source_url": video.source_url,
            "title": video.title,
            "original_caption": video.original_caption,
            "translated_caption": video.translated_caption,
            "headline": video.headline,
            "raw_file_path": video.raw_file_path,
            "processed_file_path": video.processed_file_path,
            "created_at": video.created_at,
            "updated_at": video.updated_at,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@api_router.post("/batch", status_code=201)
@inject
async def submit_batch(
    request: BatchSubmitRequest,
    use_case: BatchProcessingUseCase = Depends(Provide[Container.batch_processing_use_case]),
):
    try:
        result = await use_case.submit_batch(
            request.urls, request.account_id, request.delay_minutes
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@api_router.get("/batch/{batch_id}/status")
@inject
async def get_batch_status(
    batch_id: uuid.UUID,
    use_case: BatchProcessingUseCase = Depends(Provide[Container.batch_processing_use_case]),
):
    try:
        return await use_case.get_batch_status(batch_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@api_router.post("/accounts", status_code=201)
@inject
async def create_account(
    request: AccountCreateRequest,
    use_case: AccountManagementUseCase = Depends(Provide[Container.account_management_use_case]),
):
    try:
        account = await use_case.create_account(
            request.name,
            request.profile_id,
            request.platform,
            request.proxy_url,
        )
        return {
            "id": str(account.id),
            "name": account.name,
            "profile_id": account.profile_id,
            "platform": account.platform,
            "status": account.status,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@api_router.get("/accounts")
@inject
async def list_accounts(
    status: str = "active",
    limit: int = 50,
    use_case: AccountManagementUseCase = Depends(Provide[Container.account_management_use_case]),
):
    try:
        accounts = await use_case.list_accounts(status, limit)
        return [
            {
                "id": str(account.id),
                "name": account.name,
                "profile_id": account.profile_id,
                "platform": account.platform,
                "status": account.status,
            }
            for account in accounts
        ]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@api_router.put("/accounts/{account_id}")
@inject
async def update_account(
    account_id: uuid.UUID,
    request: AccountUpdateRequest,
    use_case: AccountManagementUseCase = Depends(Provide[Container.account_management_use_case]),
):
    try:
        account = await use_case.update_account(
            account_id, status=request.status, proxy_url=request.proxy_url
        )
        return {
            "id": str(account.id),
            "name": account.name,
            "profile_id": account.profile_id,
            "platform": account.platform,
            "status": account.status,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@api_router.delete("/accounts/{account_id}")
@inject
async def delete_account(
    account_id: uuid.UUID,
    use_case: AccountManagementUseCase = Depends(Provide[Container.account_management_use_case]),
):
    try:
        account = await use_case.deactivate_account(account_id)
        return {
            "id": str(account.id),
            "name": account.name,
            "status": account.status,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


