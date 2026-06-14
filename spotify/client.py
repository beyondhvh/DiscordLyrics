import asyncio
import time


class SpotifyClient:
    def __init__(self):
        self._reader_task: asyncio.Task | None = None
        self._track_id_counter = 0
        self._mgr = None

        self._current_key: str | None = None
        self._latest: dict | None = None

        self._is_playing = False
        self._base_pos: int = 0
        self._base_time: float = 0.0
        self._paused_pos: int = 0
        self._last_smtc_pos: int | None = None

    async def start(self):
        if self._reader_task is not None:
            return
        from winrt.windows.media.control import (
            GlobalSystemMediaTransportControlsSessionManager as MediaManager,
        )
        self._mgr = await MediaManager.request_async()
        self._reader_task = asyncio.create_task(self._reader_loop())

    def _timer_pos(self) -> int:
        if self._is_playing:
            return self._base_pos + int((time.monotonic() - self._base_time) * 1000)
        return self._paused_pos

    async def _reader_loop(self):
        while True:
            try:
                session = self._mgr.get_current_session()
                if session is None:
                    if self._latest is not None:
                        self._latest = None
                        self._current_key = None
                    await asyncio.sleep(1)
                    continue

                props = await session.try_get_media_properties_async()
                if not props or not props.title:
                    await asyncio.sleep(1)
                    continue

                timeline = session.get_timeline_properties()
                playback = session.get_playback_info()

                smtc_pos = int(timeline.position.total_seconds() * 1000)
                smtc_playing = playback.playback_status == 4
                key = f"{props.title}\x00{props.artist}"

                if key != self._current_key:
                    self._current_key = key
                    self._track_id_counter += 1
                    self._last_smtc_pos = None
                    self._latest = {
                        "is_playing": smtc_playing,
                        "progress_ms": smtc_pos,
                        "item": {
                            "id": str(self._track_id_counter),
                            "name": props.title,
                            "artists": [{"name": props.artist or "Unknown"}],
                        },
                    }

                if smtc_playing != self._is_playing:
                    if smtc_playing:
                        self._is_playing = True
                    else:
                        self._paused_pos = self._timer_pos()
                        self._is_playing = False

                if smtc_playing and smtc_pos != self._last_smtc_pos:
                    self._base_pos = smtc_pos
                    self._base_time = time.monotonic()
                    self._last_smtc_pos = smtc_pos

            except Exception as e:
                print(f"SMTC reader error: {e}")
            await asyncio.sleep(1)

    async def get_current_playback(self) -> dict | None:
        if self._latest is None:
            return None
        pos = self._timer_pos()
        return {
            "is_playing": self._is_playing,
            "progress_ms": pos,
            "item": self._latest["item"],
        }

    async def close(self):
        if self._reader_task:
            self._reader_task.cancel()
            self._reader_task = None
        self._latest = None
        self._mgr = None
