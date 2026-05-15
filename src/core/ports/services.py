from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class ICrawler(ABC):
    @abstractmethod
    async def get_video_metadata(self, url: str) -> dict:
        pass
    
    @abstractmethod
    async def download_video(self, url: str, output_path: str) -> str:
        pass

class IVideoEditor(ABC):
    @abstractmethod
    async def process_video(
        self,
        input_path: str,
        voiceover_path: Optional[str],
        headline: Optional[str],
        options: dict
    ) -> str:
        pass

class IUploader(ABC):
    @abstractmethod
    async def upload_video(
        self,
        account_id: str,
        video_path: str,
        caption: str
    ) -> bool:
        pass

class IAIService(ABC):
    @abstractmethod
    async def translate_caption(self, text: str) -> str:
        pass

class ITTSService(ABC):
    @abstractmethod
    async def generate_speech(self, text: str, output_path: str) -> str:
        pass

class ICache(ABC):
    @abstractmethod
    async def get(self, key: str) -> Optional[str]:
        pass
    
    @abstractmethod
    async def set(self, key: str, value: str, ttl: int) -> bool:
        pass

    @abstractmethod
    async def delete(self, key: str) -> bool:
        pass

    @abstractmethod
    async def exists(self, key: str) -> bool:
        pass

    @abstractmethod
    async def expire(self, key: str, ttl: int) -> bool:
        pass

class IMessageQueue(ABC):
    @abstractmethod
    async def enqueue(self, task_type: str, payload: dict, priority: int) -> str:
        pass


class ILogger(ABC):
    @abstractmethod
    def log(
        self,
        level: str,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None,
    ) -> None:
        pass


class IMetricsCollector(ABC):
    @abstractmethod
    def inc_counter(
        self, name: str, value: int = 1, labels: Optional[Dict[str, str]] = None
    ) -> None:
        pass

    @abstractmethod
    def observe_histogram(
        self, name: str, value: float, labels: Optional[Dict[str, str]] = None
    ) -> None:
        pass

    @abstractmethod
    def set_gauge(
        self, name: str, value: float, labels: Optional[Dict[str, str]] = None
    ) -> None:
        pass


class ITracer(ABC):
    @abstractmethod
    def start_span(
        self, name: str, attributes: Optional[Dict[str, Any]] = None
    ) -> Any:
        pass


class IRateLimiter(ABC):
    @abstractmethod
    async def check(
        self, key: str, limit: Optional[int] = None
    ) -> tuple[bool, int, int, int]:
        pass
