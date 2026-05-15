from __future__ import annotations

import os

from infrastructure.services.ai_service import AsyncAIService
from infrastructure.services.crawler import AsyncCrawler
from infrastructure.services.mock_services import (
    MockAIService,
    MockCrawler,
    MockTTSService,
    MockUploader,
    MockVideoEditor,
)
from infrastructure.services.tts_service import AsyncTTSService
from infrastructure.services.uploader import AsyncUploader
from infrastructure.services.video_editor import AsyncVideoEditor


def _use_mock() -> bool:
    value = os.getenv("USE_MOCK_SERVICES", "true").lower()
    return value in {"1", "true", "yes"}


def get_crawler():
    return MockCrawler() if _use_mock() else AsyncCrawler()


def get_video_editor():
    return MockVideoEditor() if _use_mock() else AsyncVideoEditor()


def get_uploader():
    return MockUploader() if _use_mock() else AsyncUploader()


def get_ai_service():
    return MockAIService() if _use_mock() else AsyncAIService()


def get_tts_service():
    return MockTTSService() if _use_mock() else AsyncTTSService()
