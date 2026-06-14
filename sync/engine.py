import asyncio

from config import POLL_INTERVAL, STATUS_NO_SONG, STATUS_PAUSED, SYNC_OFFSET
from spotify.client import SpotifyClient
from lyrics.provider import LyricsProvider
from discord_bot.updater import DiscordUpdater


class SyncEngine:
    def __init__(
        self,
        spotify: SpotifyClient,
        lyrics: LyricsProvider,
        discord: DiscordUpdater,
        on_song=None,
        on_status=None,
    ):
        self._spotify = spotify
        self._lyrics = lyrics
        self._discord = discord
        self._on_song = on_song
        self._on_status = on_status
        self._running = False
        self._current_track_id: str | None = None
        self._lyric_lines: list[tuple[float, str]] = []
        self._last_lyric_index: int = -1
        self._was_paused: bool = False

    async def run(self):
        self._running = True
        while self._running:
            try:
                playback = await self._spotify.get_current_playback()
                if playback is None:
                    await self._discord.update_status(STATUS_NO_SONG)
                    self._current_track_id = None
                    self._lyric_lines = []
                    self._last_lyric_index = -1
                    self._notify_song(STATUS_NO_SONG)
                    self._notify_status(STATUS_NO_SONG)
                    await asyncio.sleep(POLL_INTERVAL)
                    continue

                is_playing = playback.get("is_playing", False)
                progress_ms = playback.get("progress_ms", 0)
                item = playback.get("item")
                if not item:
                    if not is_playing:
                        await self._discord.update_status(STATUS_PAUSED)
                        self._notify_status(STATUS_PAUSED)
                    else:
                        await self._discord.update_status(STATUS_NO_SONG)
                        self._notify_status(STATUS_NO_SONG)
                    await asyncio.sleep(POLL_INTERVAL)
                    continue

                track_id = item.get("id", "")
                track_name = item.get("name", "Unknown")
                artists = ", ".join(a.get("name", "") for a in item.get("artists", []))

                if track_id != self._current_track_id:
                    self._current_track_id = track_id
                    self._lyric_lines = await self._lyrics.fetch_lyrics(track_name, artists, track_id)
                    self._last_lyric_index = -1
                    self._was_paused = False
                    self._notify_song(f"{track_name} - {artists}")

                if not is_playing:
                    if not self._was_paused:
                        await self._discord.update_status(STATUS_PAUSED)
                        self._notify_status(STATUS_PAUSED)
                        self._was_paused = True
                    await asyncio.sleep(POLL_INTERVAL)
                    continue

                self._was_paused = False

                if not self._lyric_lines:
                    await self._discord.update_status(track_name)
                    self._notify_status(track_name)
                    await asyncio.sleep(POLL_INTERVAL)
                    continue

                progress_sec = progress_ms / 1000.0 + SYNC_OFFSET
                current_index = self._find_lyric_index(progress_sec)

                if current_index != self._last_lyric_index and 0 <= current_index < len(self._lyric_lines):
                    self._last_lyric_index = current_index
                    line_text = self._lyric_lines[current_index][1]
                    discord_status = f"{line_text} - {track_name} - {artists}"
                    await self._discord.update_status(discord_status)
                    self._notify_status(line_text)

                await asyncio.sleep(POLL_INTERVAL)

            except Exception as e:
                print(f"Sync engine error: {e}")
                await asyncio.sleep(POLL_INTERVAL * 2)

    def _find_lyric_index(self, progress_sec: float) -> int:
        if not self._lyric_lines:
            return -1
        for i in range(len(self._lyric_lines) - 1, -1, -1):
            if self._lyric_lines[i][0] <= progress_sec:
                return i
        return 0

    def _notify_song(self, text: str):
        if self._on_song:
            self._on_song(text)

    def _notify_status(self, text: str):
        if self._on_status:
            self._on_status(text)

    def stop(self):
        self._running = False
