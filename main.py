import asyncio
import threading

from config import DISCORD_TOKEN
from spotify.client import SpotifyClient
from lyrics.provider import LyricsProvider
from discord_bot.updater import DiscordUpdater
from sync.engine import SyncEngine
from gui.window import MainWindow


class App:
    def __init__(self, window: MainWindow):
        self._window = window
        self._spotify = SpotifyClient()
        self._lyrics = LyricsProvider()
        self._discord = DiscordUpdater()
        self._engine: SyncEngine | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._thread: threading.Thread | None = None
        self._loop_ready = threading.Event()

    def _run_async_loop(self):
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        self._loop_ready.set()
        self._loop.run_forever()

    async def _start_engine(self):
        if not DISCORD_TOKEN:
            self._window.after_safe(lambda: self._window.update_status("DISCORD_TOKEN not set in .env"))
            self._window.reset_buttons()
            return
        try:
            await self._spotify.start()
        except Exception as e:
            print(f"Spotify client start failed: {e}")
            self._window.after_safe(lambda: self._window.update_status(f"Spotify reader failed"))
            self._window.reset_buttons()
            return
        self._engine = SyncEngine(
            self._spotify,
            self._lyrics,
            self._discord,
            on_song=self._window.update_song,
            on_status=self._window.update_status,
        )
        try:
            await self._engine.run()
        except Exception as e:
            print(f"Engine error: {e}")
            self._window.after_safe(lambda: self._window.update_status("Engine error"))
            self._window.reset_buttons()

    def start(self):
        if self._loop is None:
            self._thread = threading.Thread(target=self._run_async_loop, daemon=True)
            self._thread.start()
            self._loop_ready.wait()
        if self._loop:
            asyncio.run_coroutine_threadsafe(self._start_engine(), self._loop)

    def stop(self):
        if self._engine:
            self._engine.stop()
        if self._loop:
            async def cleanup():
                await self._discord.clear_status()
                await self._discord.close()
                await self._spotify.close()
                await self._lyrics.close()
            asyncio.run_coroutine_threadsafe(cleanup(), self._loop)

    def quit(self):
        self.stop()
        if self._loop:
            self._loop.call_soon_threadsafe(self._loop.stop)


def main():
    window = MainWindow(None, None)
    app = App(window)
    window._start_cb = app.start
    window._stop_cb = app.stop
    window.run()
    app.quit()


if __name__ == "__main__":
    main()
