"""HTTP server for the demo app. Only the Python standard library is used.

Endpoints
  GET  /                      index page with links to every demo
  GET  /<page>.html           demo pages from demo_app/static
  GET  /late-app.js?delay=MS  the script that attaches click handlers, served late
  GET  /api/items?delay=MS    five items, after a delay
  GET  /api/search?q=&delay=  search results, after a delay
  POST /api/orders            create an order: {"email": ..., "total_cents": ...}
  GET  /api/orders?email=     orders for one customer
  POST /api/login             {"user": ..., "ttl": seconds} sets a session cookie
  GET  /api/me                the user for the session cookie, or 401
  GET  /api/chat?chunk_ms=&fail_after=
                              a streamed answer, one word per chunk; fail_after=N
                              drops the connection after N words

Every server has its own SQLite file, so parallel test workers that each
start a server never share data.
"""

from __future__ import annotations

import json
import secrets
import sqlite3
import tempfile
import threading
import time
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

STATIC_DIR = Path(__file__).parent / "static"
MAX_DELAY_MS = 10_000

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    status TEXT NOT NULL,
    total_cents INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_orders_created ON orders(created_at);
"""

ITEMS = ["Alpha", "Bravo", "Charlie", "Delta", "Echo"]
CHAT_REPLY = "The capital of France is Paris."

CATALOG = [
    "Selenium WebDriver",
    "Selenium Grid",
    "Playwright",
    "pytest",
    "pytest-xdist",
    "Waitless",
    "Visual Guard",
]


def _delay_from(query: dict[str, list[str]], default_ms: int = 0) -> float:
    """Read ?delay=MS from the query string and return seconds."""
    raw = query.get("delay", [str(default_ms)])[0]
    try:
        ms = int(raw)
    except ValueError:
        ms = default_ms
    return max(0, min(ms, MAX_DELAY_MS)) / 1000


class _Handler(SimpleHTTPRequestHandler):
    server: "_LabHTTPServer"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    # Keep the test output clean. Set LAB_SERVER_LOG=1 to see requests.
    def log_message(self, format, *args):  # noqa: A002 (name from the base class)
        if self.server.verbose:
            super().log_message(format, *args)

    # ---- helpers -------------------------------------------------------
    def _send_json(self, payload, status=HTTPStatus.OK, headers=None):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length))
        except json.JSONDecodeError:
            return None

    def _session_user(self):
        cookie = self.headers.get("Cookie", "")
        for part in cookie.split(";"):
            name, _, value = part.strip().partition("=")
            if name == "lab_session":
                return self.server.lookup_session(value)
        return None

    def end_headers(self):
        # Static files must not be cached, or a changed demo page could be missed.
        if not self.path.startswith("/api/"):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    # ---- routes --------------------------------------------------------
    def do_GET(self):  # noqa: N802 (name from the base class)
        url = urlparse(self.path)
        query = parse_qs(url.query)

        if url.path == "/late-app.js":
            time.sleep(_delay_from(query, 800))
            body = (STATIC_DIR / "js" / "late-app.js").read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/javascript")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if url.path == "/api/chat":
            self._stream_chat(query)
            return

        if url.path == "/api/items":
            time.sleep(_delay_from(query))
            self._send_json({"items": ITEMS})
            return

        if url.path == "/api/search":
            time.sleep(_delay_from(query))
            term = query.get("q", [""])[0].strip().lower()
            matches = [name for name in CATALOG if term and term in name.lower()]
            self._send_json({"query": term, "results": matches})
            return

        if url.path == "/api/orders":
            email = query.get("email", [""])[0]
            self._send_json({"orders": self.server.orders_for(email)})
            return

        if url.path == "/api/me":
            user = self._session_user()
            if user is None:
                self._send_json({"error": "not logged in"}, HTTPStatus.UNAUTHORIZED)
            else:
                self._send_json({"user": user})
            return

        if url.path == "/":
            self.path = "/index.html"
        super().do_GET()

    def _stream_chat(self, query):
        """Send the answer one word at a time with chunked transfer encoding.
        With fail_after, stop without the final chunk and drop the connection,
        which the browser reports as a network error: a failed stream."""
        chunk_seconds = _delay_from({"delay": query.get("chunk_ms", ["150"])})
        try:
            fail_after = int(query.get("fail_after", ["-1"])[0])
        except ValueError:
            fail_after = -1
        words = CHAT_REPLY.split(" ")
        self.protocol_version = "HTTP/1.1"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Transfer-Encoding", "chunked")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.close_connection = True
        for index, word in enumerate(words):
            if index == fail_after:
                return  # no final chunk: the stream breaks here
            piece = (word if index == 0 else " " + word).encode()
            self.wfile.write(f"{len(piece):X}\r\n".encode() + piece + b"\r\n")
            self.wfile.flush()
            time.sleep(chunk_seconds)
        self.wfile.write(b"0\r\n\r\n")

    def do_POST(self):  # noqa: N802 (name from the base class)
        url = urlparse(self.path)
        data = self._read_json()
        if data is None:
            self._send_json({"error": "body must be JSON"}, HTTPStatus.BAD_REQUEST)
            return

        if url.path == "/api/orders":
            email = str(data.get("email", "")).strip()
            total = data.get("total_cents")
            if not email or not isinstance(total, int) or total <= 0:
                self._send_json(
                    {"error": "email and a positive integer total_cents are required"},
                    HTTPStatus.BAD_REQUEST,
                )
                return
            time.sleep(_delay_from(parse_qs(url.query)))
            order = self.server.create_order(email, total)
            self._send_json(order, HTTPStatus.CREATED)
            return

        if url.path == "/api/login":
            user = str(data.get("user", "")).strip()
            if not user:
                self._send_json({"error": "user is required"}, HTTPStatus.BAD_REQUEST)
                return
            ttl = int(data.get("ttl", 3600))
            token = self.server.create_session(user, ttl)
            self._send_json(
                {"user": user, "expires_in": ttl},
                headers={"Set-Cookie": f"lab_session={token}; Path=/; HttpOnly; SameSite=Lax"},
            )
            return

        self._send_json({"error": "not found"}, HTTPStatus.NOT_FOUND)


class _LabHTTPServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, db_path: Path, verbose: bool = False):
        super().__init__(address, _Handler)
        self.verbose = verbose
        self.db_path = db_path
        self._lock = threading.Lock()
        self._sessions: dict[str, tuple[str, float]] = {}
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    def handle_error(self, request, client_address):
        # A browser that closes the page early drops its open requests.
        # That is normal in tests, so do not print a traceback for it.
        import sys

        if isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError)):
            return
        super().handle_error(request, client_address)

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def create_order(self, email: str, total_cents: int) -> dict:
        with self._lock, self._connect() as conn:
            conn.execute("INSERT OR IGNORE INTO users (email) VALUES (?)", (email,))
            user_id = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()[0]
            order_id = conn.execute(
                "INSERT INTO orders (user_id, status, total_cents, created_at) "
                "VALUES (?, 'PAID', ?, datetime('now'))",
                (user_id, total_cents),
            ).lastrowid
        return {"id": order_id, "email": email, "status": "PAID", "total_cents": total_cents}

    def orders_for(self, email: str) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT o.id, o.status, o.total_cents FROM orders o "
                "JOIN users u ON u.id = o.user_id WHERE u.email = ? ORDER BY o.id",
                (email,),
            ).fetchall()
        return [{"id": r[0], "status": r[1], "total_cents": r[2]} for r in rows]

    def create_session(self, user: str, ttl: int) -> str:
        token = secrets.token_hex(16)
        with self._lock:
            self._sessions[token] = (user, time.time() + ttl)
        return token

    def lookup_session(self, token: str):
        with self._lock:
            entry = self._sessions.get(token)
        if entry is None or entry[1] < time.time():
            return None
        return entry[0]


class DemoServer:
    """A running demo app. Use start_server() to create one."""

    def __init__(self, httpd: _LabHTTPServer, thread: threading.Thread, tmpdir):
        self._httpd = httpd
        self._thread = thread
        self._tmpdir = tmpdir

    @property
    def base_url(self) -> str:
        host, port = self._httpd.server_address[:2]
        return f"http://{host}:{port}"

    @property
    def db_path(self) -> Path:
        return self._httpd.db_path

    def stop(self) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=5)
        self._tmpdir.cleanup()


def start_server(host: str = "127.0.0.1", port: int = 0, verbose: bool = False) -> DemoServer:
    """Start the demo app in a background thread. Port 0 picks a free port."""
    tmpdir = tempfile.TemporaryDirectory(prefix="lab-demo-")
    httpd = _LabHTTPServer((host, port), Path(tmpdir.name) / "shop.db", verbose=verbose)
    thread = threading.Thread(target=httpd.serve_forever, name="demo-app", daemon=True)
    thread.start()
    return DemoServer(httpd, thread, tmpdir)
