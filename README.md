# Minifin : a minimal headless jellyfin client

## Purpose

Run small client in python on a cheapo Raspberry pi zero clone, so my kids can listen to music and discover our music library without touching a PC or a smartphone (still young).

## How

- `jellyfin-apiclient-python` library (https://github.com/jellyfin/jellyfin-apiclient-python)

## Setup and playback

Install Python dependencies with `pip install -r src/requirements.txt` and install
FFmpeg's `ffplay` executable using your system package manager. Configure
`src/config.py` (copy `src/config.example.py` if needed) with your Jellyfin
server URL and account. Use a unique `unique_id` for each device. The config
file contains credentials and is ignored by Git; keep it private. Leave
`auth_ssl` enabled to verify HTTPS certificates.

Run `python src/minifin.py` to play one randomly selected song, or
`python src/minifin.py --search "song name"` to play a random matching song.
Press Ctrl+C to stop playback. The account must have access to a music library,
and the machine must have a working audio output.
