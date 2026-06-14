import aiohttp

from config import LRCLIB_BASE_URL


class LyricsProvider:
    def __init__(self):
        self._session: aiohttp.ClientSession | None = None
        self._last_track_id: str | None = None
        self._cached: list[tuple[float, str]] = []

    async def _ensure_session(self):
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()

    async def fetch_lyrics(self, track_name: str, artist_name: str, track_id: str) -> list[tuple[float, str]]:
        if track_id == self._last_track_id:
            return self._cached
        self._last_track_id = track_id
        await self._ensure_session()
        search_url = f"{LRCLIB_BASE_URL}/search"
        params = {"q": f"{track_name} {artist_name}"}
        try:
            async with self._session.get(search_url, params=params) as resp:
                if resp.status != 200:
                    self._cached = []
                    return self._cached
                results = await resp.json()
            if not results:
                self._cached = []
                return self._cached
            best = results[0]
            song_id = best.get("id")
            if not song_id:
                self._cached = []
                return self._cached
            async with self._session.get(f"{LRCLIB_BASE_URL}/get/{song_id}") as lrc_resp:
                if lrc_resp.status != 200:
                    self._cached = []
                    return self._cached
                lrc_data = await lrc_resp.json()
            raw = lrc_data.get("syncedLyrics", "")
            if not raw:
                self._cached = []
                return self._cached
            self._cached = self._parse_lrc(raw)
            return self._cached
        except Exception:
            self._cached = []
            return self._cached

    def _parse_lrc(self, raw: str) -> list[tuple[float, str]]:
        import re
        pattern = re.compile(r"\[(\d+):(\d+\.\d+)\](.*)")
        lines = []
        for line in raw.strip().split("\n"):
            m = pattern.match(line.strip())
            if m:
                mins = int(m.group(1))
                secs = float(m.group(2))
                timestamp = mins * 60 + secs
                text = m.group(3).strip()
                if text:
                    lines.append((timestamp, text))
        return sorted(lines, key=lambda x: x[0])

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
