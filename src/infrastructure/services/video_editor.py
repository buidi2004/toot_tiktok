from __future__ import annotations

import asyncio
import os
from typing import Optional

from core.domain.exceptions import InfrastructureException
from core.ports.services import IVideoEditor


class AsyncVideoEditor(IVideoEditor):
    def __init__(self, ffmpeg_path: str = "ffmpeg") -> None:
        self.ffmpeg_path = ffmpeg_path

    async def process_video(
        self,
        input_path: str,
        voiceover_path: Optional[str],
        headline: Optional[str],
        options: dict,
    ) -> str:
        output_path = options.get("output_path") if options else None
        if not output_path:
            output_path = _default_output_path(input_path)
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

        command = [self.ffmpeg_path, "-y"]
        hwaccel = options.get("hwaccel") if options else None
        if hwaccel:
            command += ["-hwaccel", hwaccel]
        command += ["-i", input_path]

        if voiceover_path:
            command += [
                "-i",
                voiceover_path,
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-shortest",
            ]

        command += ["-c:v", "libx264", "-preset", "faster", "-c:a", "aac", output_path]
        extra_args = options.get("extra_args") if options else None
        if extra_args:
            command += list(extra_args)

        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await process.communicate()
            if process.returncode != 0:
                raise InfrastructureException(
                    "ffmpeg failed",
                    {"stderr": stderr.decode(errors="ignore")},
                )
            return output_path
        except Exception as exc:
            if isinstance(exc, InfrastructureException):
                raise
            raise InfrastructureException("video processing failed", {"error": str(exc)}) from exc


def _default_output_path(input_path: str) -> str:
    if "raw" in input_path:
        return input_path.replace("raw", "processed")
    base, ext = os.path.splitext(input_path)
    if not ext:
        ext = ".mp4"
    return f"{base}_processed{ext}"
