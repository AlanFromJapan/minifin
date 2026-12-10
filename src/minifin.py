import argparse
import subprocess
import sys
from urllib.parse import quote

import requests
from jellyfin_apiclient_python import JellyfinClient
from jellyfin_apiclient_python.connection_manager import CONNECTION_STATE
from jellyfin_apiclient_python.exceptions import HTTPException


def play_audio(client, item_id, verify_ssl):
    server_url = client.config.data["auth.server"].rstrip("/")
    token = client.config.data["auth.token"]
    url = f"{server_url}/Audio/{quote(item_id, safe='')}/stream"
    headers = {"Authorization": f'MediaBrowser Token="{token}"'}

    with requests.get(
        url, params={"static": "true"}, headers=headers, stream=True,
        timeout=(5, 30), verify=verify_ssl, allow_redirects=False,
    ) as response:
        response.raise_for_status()
        if 300 <= response.status_code < 400:
            raise RuntimeError("The audio stream redirected; refusing to forward credentials.")

        player = subprocess.Popen(
            ["ffplay", "-nodisp", "-autoexit", "-loglevel", "error", "-i", "pipe:0"],
            stdin=subprocess.PIPE,
        )
        broken_pipe = False
        try:
            assert player.stdin is not None
            try:
                for chunk in response.iter_content(chunk_size=65536):
                    if chunk:
                        player.stdin.write(chunk)
                player.stdin.close()
            except BrokenPipeError:
                broken_pipe = True
                try:
                    player.stdin.close()
                except BrokenPipeError:
                    pass
        except BaseException:
            player.kill()
            player.wait()
            if player.stdin is not None:
                try:
                    player.stdin.close()
                except BrokenPipeError:
                    pass
            raise
        if player.wait() != 0 or broken_pipe:
            raise RuntimeError("Audio playback failed.")


def run(config, search=None):
    client = JellyfinClient()
    client.config.app(
        config["app_name"], config["app_version"],
        config["machine_name"], config["unique_id"],
    )
    client.config.data["auth.ssl"] = config["auth_ssl"]

    try:
        state = client.auth.connect_to_address(config["server_url"])
        if not state or state.get("State") not in (
            CONNECTION_STATE.ServerSignIn, CONNECTION_STATE.SignedIn,
        ):
            raise RuntimeError("Could not connect to the Jellyfin server.")

        server_url = client.config.data["auth.server"]
        if not client.auth.login(server_url, config["username"], config["password"]):
            raise RuntimeError("Jellyfin login failed. Check your username and password.")

        params = {
            "Recursive": True,
            "IncludeItemTypes": "Audio",
            "SortBy": "Random",
            "Limit": 1,
        }
        if search:
            params["SearchTerm"] = search
        result = client.jellyfin.user_items(params=params)
        if not isinstance(result, dict) or not isinstance(result.get("Items"), list):
            raise RuntimeError("The Jellyfin server returned an invalid music library response.")
        if not result["Items"]:
            raise RuntimeError("No matching music was found in the Jellyfin library.")
        item = result["Items"][0]
        print(f"Playing: {item['Name']}", flush=True)
        play_audio(client, item["Id"], config["auth_ssl"])
    finally:
        client.stop()


def main():
    parser = argparse.ArgumentParser(description="Play a random song from Jellyfin.")
    parser.add_argument("--search", help="only play a song matching this search")
    args = parser.parse_args()

    try:
        from config import config
    except ModuleNotFoundError as error:
        if error.name != "config":
            raise
        print("Error: copy src/config.example.py to src/config.py and configure it.", file=sys.stderr)
        return 1

    try:
        run(config, args.search)
    except (HTTPException, requests.RequestException, OSError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nPlayback stopped.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
