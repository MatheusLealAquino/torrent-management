from __future__ import annotations

import argparse
import json
import mimetypes
import socket
import subprocess
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


PROJECT_DIR = Path(__file__).resolve().parent
STATIC_DIR = PROJECT_DIR / "static"
DEFAULT_QBITTORRENT_EXE = r"C:\Program Files\qBittorrent\qbittorrent.exe"


def get_local_ip() -> str | None:
    """Best-effort discovery of the LAN IP used to reach the local router."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return None


def send_json(handler: BaseHTTPRequestHandler, status: HTTPStatus, payload: dict[str, Any]) -> None:
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class TorrentRequestHandler(BaseHTTPRequestHandler):
    server_version = "TorrentManagement/1.0"

    def do_GET(self) -> None:
        if self.path == "/" or self.path == "/index.html":
            self.serve_static_file(STATIC_DIR / "index.html")
            return

        if self.path.startswith("/static/"):
            relative_path = self.path.removeprefix("/static/")
            self.serve_static_file(STATIC_DIR / relative_path)
            return

        send_json(self, HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:
        if self.path != "/api/torrents":
            send_json(self, HTTPStatus.NOT_FOUND, {"error": "Not found"})
            return

        content_length = self.headers.get("Content-Length")
        if content_length is None:
            send_json(self, HTTPStatus.LENGTH_REQUIRED, {"error": "Content-Length is required"})
            return

        try:
            raw_body = self.rfile.read(int(content_length))
            payload = json.loads(raw_body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            send_json(self, HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON body"})
            return

        magnet = payload.get("magnet")
        if not isinstance(magnet, str) or not magnet.strip().startswith("magnet:?"):
            send_json(self, HTTPStatus.BAD_REQUEST, {"error": "A valid magnet link is required"})
            return

        magnet = magnet.strip()
        qbt_exe = getattr(self.server, "qbittorrent_exe", DEFAULT_QBITTORRENT_EXE)

        try:
            subprocess.Popen([qbt_exe, magnet])
        except OSError as exc:
            send_json(
                self,
                HTTPStatus.INTERNAL_SERVER_ERROR,
                {"error": f"Failed to start qBittorrent: {exc}"},
            )
            return

        send_json(self, HTTPStatus.ACCEPTED, {"ok": True, "message": "Torrent sent to qBittorrent"})

    def serve_static_file(self, file_path: Path) -> None:
        try:
            resolved = file_path.resolve()
            resolved.relative_to(STATIC_DIR.resolve())
        except ValueError:
            send_json(self, HTTPStatus.FORBIDDEN, {"error": "Forbidden"})
            return

        if not resolved.is_file():
            send_json(self, HTTPStatus.NOT_FOUND, {"error": "Not found"})
            return

        content_type = mimetypes.guess_type(resolved.name)[0] or "application/octet-stream"
        body = resolved.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: Any) -> None:
        print(f"{self.address_string()} - {format % args}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Local web UI to send magnet links to qBittorrent.")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind. Use 0.0.0.0 for LAN access.")
    parser.add_argument("--port", default=8080, type=int, help="Port to listen on.")
    parser.add_argument(
        "--qbittorrent-exe",
        default=DEFAULT_QBITTORRENT_EXE,
        help="Path to qbittorrent.exe.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    server = ThreadingHTTPServer((args.host, args.port), TorrentRequestHandler)
    server.qbittorrent_exe = args.qbittorrent_exe

    local_ip = get_local_ip()
    print("Running on:")
    print(f"http://localhost:{args.port}")
    if local_ip:
        print(f"http://{local_ip}:{args.port}")
    print("Press Ctrl+C to stop.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
