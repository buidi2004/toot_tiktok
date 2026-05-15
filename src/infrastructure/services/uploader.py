from __future__ import annotations

import os

from core.domain.exceptions import InfrastructureException
from core.ports.services import IUploader


class AsyncUploader(IUploader):
    async def upload_video(self, account_id: str, video_path: str, caption: str) -> bool:
        if not os.path.exists(video_path):
            raise InfrastructureException(
                "video file not found",
                {"video_path": video_path, "account_id": account_id},
            )
        return True
