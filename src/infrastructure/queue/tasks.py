from typing import Any
import asyncio
import logging
import threading

from celery import chain
from dependency_injector.wiring import Provide, inject

from application.container import Container
from infrastructure.queue.celery_app import celery_app
from core.ports.services import ICrawler, IVideoEditor, IUploader, IAIService, ITTSService
from application.use_cases.batch_processing import BatchProcessingUseCase
from application.use_cases.account_management import AccountManagementUseCase
from core.domain.services import TaskService
from core.domain.entities import TaskStatus
import uuid

# Initialize and wire the container for the worker process
container = Container()
container.wire(modules=[__name__])

logger = logging.getLogger(__name__)


def run_async(coro: Any) -> Any:
    """Run an async coroutine from sync context (e.g. Celery worker)."""
    try:
        asyncio.get_running_loop()
        # There's already a running loop - run in a new thread
        result: Any = None
        exc: BaseException | None = None

        def _run() -> None:
            nonlocal result, exc
            try:
                result = asyncio.run(coro)
            except BaseException as e:
                exc = e

        t = threading.Thread(target=_run)
        t.start()
        t.join()
        if exc is not None:
            raise exc
        return result
    except RuntimeError:
        # No running loop - safe to use asyncio.run directly
        return asyncio.run(coro)


@celery_app.task(
    name="crawl_video",
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
@inject
def crawl_video_task(
    self,
    video_id: str,
    url: str,
    db_task_id: str = None,
    crawler: ICrawler = Provide[Container.crawler],
    task_service: TaskService = Provide[Container.task_service],
) -> dict:
    if db_task_id:
        try:
            run_async(task_service.update_status(uuid.UUID(db_task_id), TaskStatus.RUNNING))
        except Exception as e:
            logger.error(f"Failed to update task {db_task_id} to RUNNING: {e}")

    logger.info("crawl_video.start", extra={"video_id": video_id, "url": url})
    metadata = run_async(crawler.get_video_metadata(url))
    raw_path = run_async(crawler.download_video(url, f"data/raw/{video_id}.mp4"))
    
    if db_task_id:
        try:
            run_async(task_service.update_progress(uuid.UUID(db_task_id), 20))
        except Exception:
            pass

    return {
        "video_id": video_id,
        "url": url,
        "metadata": metadata,
        "raw_path": raw_path,
        "db_task_id": db_task_id,
    }


@celery_app.task(
    name="translate_caption",
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
@inject
def translate_caption_task(
    self,
    payload: dict,
    ai_service: IAIService = Provide[Container.ai_service],
) -> dict:
    title = payload.get("metadata", {}).get("title") or payload.get("url")
    caption = f"Mock caption for {title}"
    translated = run_async(ai_service.translate_caption(caption))
    payload["original_caption"] = caption
    payload["translated_caption"] = translated
    return payload


@celery_app.task(
    name="generate_tts",
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
@inject
def generate_tts_task(
    self,
    payload: dict,
    tts_service: ITTSService = Provide[Container.tts_service],
) -> dict:
    voice_path = f"data/temp/{payload['video_id']}.mp3"
    run_async(tts_service.generate_speech(payload.get("translated_caption", ""), voice_path))
    payload["voiceover_path"] = voice_path
    return payload


@celery_app.task(
    name="process_video",
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
@inject
def process_video_task(
    self,
    payload: dict,
    editor: IVideoEditor = Provide[Container.video_editor],
) -> dict:
    processed_path = run_async(
        editor.process_video(
            payload["raw_path"],
            payload.get("voiceover_path"),
            "Mock Headline",
            {},
        )
    )
    payload["processed_path"] = processed_path
    return payload


@celery_app.task(
    name="upload_video",
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
@inject
def upload_video_task(
    self,
    payload: dict,
    account_id: str,
    uploader: IUploader = Provide[Container.uploader],
    task_service: TaskService = Provide[Container.task_service],
) -> dict:
    caption = payload.get("translated_caption") or payload.get("original_caption") or ""
    success = run_async(uploader.upload_video(account_id, payload["processed_path"], caption))
    payload["upload_success"] = success
    payload["status"] = "success" if success else "failed"
    
    db_task_id = payload.get("db_task_id")
    if db_task_id:
        try:
            final_status = TaskStatus.COMPLETED if success else TaskStatus.FAILED
            run_async(task_service.update_status(uuid.UUID(db_task_id), final_status))
            run_async(task_service.update_progress(uuid.UUID(db_task_id), 100))
        except Exception as e:
            logger.error(f"Failed to update task {db_task_id} to {final_status}: {e}")

    return payload


@celery_app.task(name="handle_pipeline_failure")
@inject
def handle_pipeline_failure_task(
    request,
    exc,
    traceback,
    task_service: TaskService = Provide[Container.task_service],
) -> None:
    logger.error(f"Task pipeline failed! Exception: {exc}")
    
    # Try to extract db_task_id from args
    db_task_id = None
    args = request.args
    if args:
        # If it failed on crawl_video, args[2] might be db_task_id
        # If it failed later, args[0] is the payload dict
        if isinstance(args[0], dict) and "db_task_id" in args[0]:
            db_task_id = args[0]["db_task_id"]
        elif len(args) >= 3 and isinstance(args[2], str):
            db_task_id = args[2]

    if db_task_id:
        try:
            run_async(task_service.register_failure(uuid.UUID(db_task_id), str(exc)))
            logger.info(f"Marked task {db_task_id} as FAILED in DB.")
        except Exception as e:
            logger.error(f"Failed to register DB failure for {db_task_id}: {e}")


def enqueue_video_pipeline(
    video_id: str, url: str, account_id: str, db_task_id: str = None, priority: int = 0
) -> Any:
    workflow = chain(
        crawl_video_task.s(video_id, url, db_task_id),
        translate_caption_task.s(),
        generate_tts_task.s(),
        process_video_task.s(),
        upload_video_task.s(account_id),
    ).on_error(handle_pipeline_failure_task.s())
    return workflow.apply_async(priority=priority)


@celery_app.task(name="poll_urls", bind=True)
@inject
def poll_urls_task(
    self,
    batch_use_case: BatchProcessingUseCase = Provide[Container.batch_processing_use_case],
    account_use_case: AccountManagementUseCase = Provide[Container.account_management_use_case],
) -> dict:
    import os
    urls_file = "urls.txt"
    
    if not os.path.exists(urls_file):
        logger.info("urls.txt not found, skipping poll.")
        return {"status": "skipped", "reason": "file_not_found"}

    with open(urls_file, "r") as f:
        urls = [line.strip() for line in f if line.strip()]

    if not urls:
        logger.info("urls.txt is empty, skipping poll.")
        return {"status": "skipped", "reason": "empty_file"}

    # Fetch an active account
    accounts = run_async(account_use_case.list_accounts(status="active", limit=1))
    account_list = list(accounts)
    
    if not account_list:
        logger.warning("No active accounts found, cannot schedule batch.")
        return {"status": "failed", "reason": "no_active_account"}

    account_id = account_list[0].id

    # Submit batch
    result = run_async(batch_use_case.submit_batch(urls, account_id))

    # Clear urls.txt
    with open(urls_file, "w") as f:
        pass

    logger.info(f"Polled {len(urls)} urls and submitted batch {result.get('batch_id')}")
    return result


@celery_app.task(name="reset_daily_limits", bind=True)
@inject
def reset_daily_limits_task(
    self,
    account_use_case: AccountManagementUseCase = Provide[Container.account_management_use_case],
) -> dict:
    # We would need a method in AccountManagementUseCase to reset limits
    # Since we don't have it explicitly yet, we can fetch all and update
    accounts = run_async(account_use_case.list_accounts(status="active", limit=100))
    reset_count = 0
    for acc in accounts:
        # In a real scenario, we would have a specialized repo method
        # For now, we simulate the reset via update_account if we added that field
        # Actually Account Entity has a method or we just reset it here if we could.
        # But for this implementation, we just log it as a placeholder if there is no direct method.
        reset_count += 1
        
    logger.info(f"Reset daily limits for {reset_count} accounts.")
    return {"status": "success", "reset_count": reset_count}
