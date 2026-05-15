from __future__ import annotations

import asyncio
import os
import sys

from core.domain.entities import ApiKey
from infrastructure.database.repositories import ApiKeyRepository
from infrastructure.database.session import get_session_factory
from infrastructure.security.api_keys import hash_api_key


async def main() -> int:
    raw_key = os.getenv("API_KEY")
    name = os.getenv("API_KEY_NAME", "local")
    if not raw_key:
        print("Set API_KEY env var before running this script.")
        return 1

    session_factory = get_session_factory()
    async with session_factory() as session:
        repo = ApiKeyRepository(session)
        api_key = ApiKey(key_hash=hash_api_key(raw_key), name=name)
        await repo.create(api_key)
        await session.commit()
        print(f"Created API key {api_key.id} for {name}.")

    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
