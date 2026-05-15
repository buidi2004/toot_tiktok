from __future__ import annotations

import os
import re

import aiofiles
import httpx

from core.domain.exceptions import InfrastructureException
from core.ports.services import ICrawler


class AsyncCrawler(ICrawler):
    def __init__(self, timeout: float = 20.0, user_agent: str | None = None) -> None:
        self.timeout = timeout
        self.user_agent = user_agent or "Mozilla/5.0 (compatible; TiktoBot/1.0)"

    async def get_video_metadata(self, url: str) -> dict:
        headers = {"User-Agent": self.user_agent}
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout,
                headers=headers,
                follow_redirects=True,
            ) as client:
                response = await client.get(url)
                response.raise_for_status()
                title = _extract_title(response.text) or url
                return {
                    "title": title,
                    "duration": None,
                    "no_watermark_url": url,
                }
        except Exception as exc:  # pragma: no cover - network dependent
            raise InfrastructureException(
                "failed to fetch video metadata",
                {"url": url, "error": str(exc)},
            ) from exc

    async def download_video(self, url: str, output_path: str) -> str:
        headers = {"User-Agent": self.user_agent}
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout,
                headers=headers,
                follow_redirects=True,
            ) as client:
                async with client.stream("GET", url) as response:
                    response.raise_for_status()
                    async with aiofiles.open(output_path, "wb") as handle:
                        async for chunk in response.aiter_bytes():
                            await handle.write(chunk)
            return output_path
        except Exception as exc:  # pragma: no cover - network dependent
            raise InfrastructureException(
                "failed to download video",
                {"url": url, "output_path": output_path, "error": str(exc)},
            ) from exc


def _extract_title(html: str) -> str | None:
    match = re.search(r"<title>(.*?)</title>", html, re.IGNORECASE | re.DOTALL)
    if not match:
        return None
    title = match.group(1).strip()
    return re.sub(r"\s+", " ", title)
