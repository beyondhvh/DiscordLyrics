import aiohttp

from config import STATUS_MAX_LENGTH, DISCORD_TOKEN
from utils.truncate import truncate_status


_DISCORD_API = "https://discord.com/api/v9"


class DiscordUpdater:
    def __init__(self):
        self._session: aiohttp.ClientSession | None = None
        self._last_status: str | None = None

    async def _ensure_session(self):
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()

    async def update_status(self, status: str) -> bool:
        if status == self._last_status:
            return False
        truncated = truncate_status(status, STATUS_MAX_LENGTH)
        await self._ensure_session()
        try:
            async with self._session.patch(
                f"{_DISCORD_API}/users/@me/settings",
                headers={"Authorization": DISCORD_TOKEN, "Content-Type": "application/json"},
                json={"custom_status": {"text": truncated}},
            ) as resp:
                if resp.status == 429:
                    print("Discord rate limited, skipping update")
                    return False
                if resp.status == 401:
                    print("Discord token invalid or expired")
                    return False
                resp.raise_for_status()
            self._last_status = status
            return True
        except Exception as e:
            print(f"Discord status update failed: {e}")
            return False

    async def clear_status(self):
        await self._ensure_session()
        try:
            async with self._session.patch(
                f"{_DISCORD_API}/users/@me/settings",
                headers={"Authorization": DISCORD_TOKEN, "Content-Type": "application/json"},
                json={"custom_status": None},
            ) as resp:
                if resp.status not in (200, 204, 429):
                    print(f"Discord clear status: HTTP {resp.status}")
        except Exception as e:
            print(f"Discord clear status failed: {e}")
        self._last_status = None

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
