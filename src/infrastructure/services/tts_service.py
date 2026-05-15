from __future__ import annotations

import asyncio
import os

import edge_tts

from core.domain.exceptions import InfrastructureException
from core.ports.services import ITTSService


class AsyncTTSService(ITTSService):
    def __init__(self, voice: str = "vi-VN-HoaiMyNeural") -> None:
        self.voice = voice

    async def generate_speech(self, text: str, output_path: str) -> str:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        if not text:
            await asyncio.to_thread(_touch, output_path)
            return output_path

        try:
            communicate = edge_tts.Communicate(text, self.voice)
            await communicate.save(output_path)
            return output_path
        except Exception as exc:
            raise InfrastructureException(
                "TTS generation failed",
                {"error": str(exc)},
            ) from exc


def _touch(path: str) -> None:
    with open(path, "wb") as handle:
        handle.write(b"")
