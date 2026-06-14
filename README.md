# DiscordStatusLyrics

A Windows desktop app that syncs your Discord custom status with the current lyric line from whatever you're playing on Spotify.

No Spotify API keys required — reads playback directly from Windows SMTC (System Media Transport Controls).

## How it works

1. Reads the currently playing track from Spotify via Windows SMTC
2. Fetches timestamped lyrics from [LRCLIB](https://lrclib.net)
3. Tracks playback position with a timer (accurate to ~1ms between SMTC updates)
4. Updates your Discord custom status with `current lyric - Song - Artist`
5. Re-syncs automatically on track change, seek, pause, or resume

## Prerequisites

- Windows 10 or 11
- [Python](https://www.python.org/downloads/) 3.10+
- Spotify desktop app (playing music)
- Discord desktop app (running)

## Setup

```bash
# Clone the repo
git clone https://github.com/YOUR_USER/discordstatuslyrics.git
cd discordstatuslyrics

# Install dependencies
pip install -r requirements.txt

# Configure
copy .env.example .env
```

Edit `.env` and set your **Discord user token** (not a bot token):

1. Open Discord, press `Ctrl+Shift+I` to open DevTools
2. Go to the Network tab, send a message, and look for a request to `science`
3. In the request headers, copy the value of `Authorization`
4. Paste it as `DISCORD_TOKEN` in `.env`

> **Warning:** Never share your user token. Add `.env` to `.gitignore` (already done).

```env
DISCORD_CLIENT_ID=1515531083704303767
DISCORD_TOKEN=your_token_here
```

## Usage

```bash
python main.py
```

A window opens with Start/Stop buttons. Click **Start** to begin syncing.

| Status shown | When |
|---|---|
| `Nothing playing` | No music detected |
| `lyric text - Song - Artist` | Playing with lyrics found |
| `Song - Artist` | Playing, no lyrics available |
| `Paused` | Playback paused |

Press **Stop** to clear your status, or close the window to quit.

## Project structure

```
discordstatuslyrics/
  main.py              Entry point
  config.py            Constants and env loading
  spotify/client.py    SMTC reader + timer-based position tracking
  lyrics/provider.py   LRCLIB API client
  discord_bot/updater.py  Discord HTTP API (custom status)
  sync/engine.py       Main sync loop (lyric matching + status update)
  gui/window.py        tkinter UI
  utils/
    truncate.py         Status length truncation
    obfuscate.py        Watermark display
```

## Configuration

Set these in `.env`:

| Variable | Default | Description |
|---|---|---|
| `DISCORD_CLIENT_ID` | `1515531083704303767` | Discord app client ID |
| `DISCORD_TOKEN` | — | Your Discord user token |
| `SYNC_OFFSET` | `1.0` | Seconds to offset lyrics (compensates for update latency) |
| `POLL_INTERVAL` | `1.0` | SMTC poll interval (seconds) |

## Limitations

- Windows-only (uses `winrt` SMTC bindings)
- Requires a Discord user token (not a bot)
- LRCLIB must have timestamped lyrics for your song
- No system tray — uses a tkinter window

## License

MIT
