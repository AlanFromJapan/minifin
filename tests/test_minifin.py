import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import minifin


class JellyfinHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def reply(self, status, value, content_type="application/json"):
        body = json.dumps(value).encode() if content_type == "application/json" else value
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path)
        self.server.requests.append((path.path, parse_qs(path.query), self.headers))
        if path.path.lower() == "/system/info/public":
            self.reply(200, {"Id": "server", "ServerName": "Test", "Version": "1"})
        elif path.path == "/Users/user/Items":
            self.reply(200, {"Items": self.server.items})
        elif path.path == "/Audio/song/stream":
            self.reply(self.server.stream_status, self.server.audio, "audio/mpeg")
        else:
            self.reply(404, {})

    def do_POST(self):
        length = int(self.headers["Content-Length"])
        self.rfile.read(length)
        if self.path == "/Users/AuthenticateByName" and self.server.login_ok:
            self.reply(200, {"User": {"Id": "user"}, "ServerId": "server", "AccessToken": "test-token"})
        else:
            self.reply(401, {})


class FakeInput:
    def __init__(self):
        self.data = b""

    def write(self, data):
        self.data += data

    def close(self):
        pass


class FakePlayer:
    def __init__(self, returncode=0):
        self.stdin = FakeInput()
        self.returncode = returncode

    def wait(self):
        return self.returncode


class PlaybackTests(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), JellyfinHandler)
        self.server.requests = []
        self.server.items = [{"Id": "song", "Name": "A song"}]
        self.server.login_ok = True
        self.server.stream_status = 200
        self.server.audio = b"audio bytes"
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.thread.join)
        self.addCleanup(self.server.shutdown)
        self.config = {
            "app_name": "minifin", "app_version": "1", "machine_name": "test",
            "unique_id": "test-device", "auth_ssl": True,
            "server_url": f"http://127.0.0.1:{self.server.server_port}",
            "username": "test", "password": "test",
        }

    def test_authenticates_queries_and_streams_audio(self):
        player = FakePlayer()
        with patch("minifin.subprocess.Popen", return_value=player) as popen:
            minifin.run(self.config, "song")
        self.assertEqual(player.stdin.data, b"audio bytes")
        library = next(request for request in self.server.requests if request[0] == "/Users/user/Items")
        self.assertEqual(library[1]["IncludeItemTypes"], ["Audio"])
        self.assertEqual(library[1]["SearchTerm"], ["song"])
        stream = next(request for request in self.server.requests if request[0] == "/Audio/song/stream")
        self.assertEqual(stream[2]["Authorization"], 'MediaBrowser Token="test-token"')
        self.assertNotIn("test-token", str(popen.call_args))

    def test_login_failure_is_reported(self):
        self.server.login_ok = False
        with self.assertRaisesRegex(RuntimeError, "login failed"):
            minifin.run(self.config)

    def test_empty_library_is_reported(self):
        self.server.items = []
        with self.assertRaisesRegex(RuntimeError, "No matching music"):
            minifin.run(self.config)

    def test_stream_error_does_not_start_player(self):
        self.server.stream_status = 403
        with patch("minifin.subprocess.Popen") as popen:
            with self.assertRaises(requests.HTTPError):
                minifin.run(self.config)
        popen.assert_not_called()

    def test_player_failure_is_reported(self):
        with patch("minifin.subprocess.Popen", return_value=FakePlayer(1)):
            with self.assertRaisesRegex(RuntimeError, "playback failed"):
                minifin.run(self.config)

    def test_redirect_is_not_followed(self):
        self.server.stream_status = 302
        with patch("minifin.subprocess.Popen") as popen:
            with self.assertRaisesRegex(RuntimeError, "redirected"):
                minifin.run(self.config)
        popen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
