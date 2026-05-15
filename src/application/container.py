from __future__ import annotations

import os
from dependency_injector import containers, providers

from infrastructure.database.session import get_session
from infrastructure.database.repositories import (
    VideoRepository,
    TaskRepository,
    AccountRepository,
    AuditLogRepository,
    ApiKeyRepository,
)
from infrastructure.services.service_factory import (
    get_crawler,
    get_video_editor,
    get_uploader,
    get_ai_service,
    get_tts_service,
)
from infrastructure.services.metrics import get_metrics_collector
from infrastructure.services.logger import get_structured_logger
from infrastructure.services.rate_limiter import get_rate_limiter
from infrastructure.queue.message_queue import CeleryMessageQueue

from application.use_cases.video_processing import VideoProcessingUseCase, BatchProcessingUseCase
from application.use_cases.account_management import AccountManagementUseCase
from core.domain.services import TaskService


class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=[
            "presentation.api.router",
            "infrastructure.queue.tasks",
        ]
    )

    # Infrastructure
    db_session = providers.Resource(get_session)
    metrics = providers.Singleton(get_metrics_collector)
    logger = providers.Singleton(get_structured_logger, name="app")
    message_queue = providers.Singleton(CeleryMessageQueue)
    rate_limiter = providers.Singleton(get_rate_limiter)

    # Adapters (Services)
    crawler = providers.Factory(get_crawler)
    video_editor = providers.Factory(get_video_editor)
    uploader = providers.Factory(get_uploader)
    ai_service = providers.Factory(get_ai_service)
    tts_service = providers.Factory(get_tts_service)

    video_repository = providers.Factory(VideoRepository, session=db_session)
    task_repository = providers.Factory(TaskRepository, session=db_session)
    account_repository = providers.Factory(AccountRepository, session=db_session)
    audit_log_repository = providers.Factory(AuditLogRepository, session=db_session)
    api_key_repository = providers.Factory(ApiKeyRepository, session=db_session)

    # Domain Services
    task_service = providers.Factory(TaskService, task_repo=task_repository)

    # Use Cases
    video_processing_use_case = providers.Factory(
        VideoProcessingUseCase,
        video_repo=video_repository,
        task_repo=task_repository,
        queue=message_queue,
    )
    
    batch_processing_use_case = providers.Factory(
        BatchProcessingUseCase,
        video_use_case=video_processing_use_case,
        task_repo=task_repository,
    )

    account_management_use_case = providers.Factory(
        AccountManagementUseCase,
        account_repo=account_repository,
        audit_repo=audit_log_repository,
    )
