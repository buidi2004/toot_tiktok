from typing import Optional
from core.ports.services import IAIService, ICrawler, ITTSService, IUploader, IVideoEditor
import asyncio
import uuid

class MockCrawler(ICrawler):
    async def get_video_metadata(self, url: str) -> dict:
        await asyncio.sleep(1) # Simulate network delay
        return {
            "title": f"Mock Title for {url}",
            "duration": 60,
            "no_watermark_url": "mock_url"
        }
    
    async def download_video(self, url: str, output_path: str) -> str:
        await asyncio.sleep(2) # Simulate download
        return output_path

class MockVideoEditor(IVideoEditor):
    async def process_video(
        self,
        input_path: str,
        voiceover_path: Optional[str],
        headline: Optional[str],
        options: dict
    ) -> str:
        await asyncio.sleep(3) # Simulate processing
        return input_path.replace("raw", "processed")

class MockUploader(IUploader):
    async def upload_video(
        self,
        account_id: str,
        video_path: str,
        caption: str
    ) -> bool:
        await asyncio.sleep(2) # Simulate upload
        return True


class MockAIService(IAIService):
    async def translate_caption(self, text: str) -> str:
        await asyncio.sleep(1) # Simulate translation
        return f"Translated: {text}"


class MockTTSService(ITTSService):
    async def generate_speech(self, text: str, output_path: str) -> str:
        await asyncio.sleep(1) # Simulate TTS
        return output_path
