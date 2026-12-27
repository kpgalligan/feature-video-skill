"""A private Frame Job, separate from any the person has open: launched on its own scratch
socket (RC_AGENT_SOCKET), driven over MCP on that socket, and quit at the end."""

import http.client
import json
import os
import shutil
import socket
import subprocess
import tempfile
import time
from pathlib import Path

APP = Path(os.environ.get("FRAMEJOB_APP", "/Applications/Frame Job.app"))
TICKS = 600_000  # Frame Job's time unit, per second


def ticks(seconds):
    return int(round(seconds * TICKS))


class ToolError(Exception):
    pass


class _UnixConnection(http.client.HTTPConnection):
    def __init__(self, path, timeout):
        super().__init__("localhost", timeout=timeout)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.path)


class FrameJob:
    def __init__(self, log_path):
        # mkdtemp keeps the socket path under macOS's 103-byte limit.
        self.folder = tempfile.mkdtemp(prefix="fv-")
        self.socket = str(Path(self.folder) / "agent.sock")
        self.session, self.serial = None, 0
        self.log = open(log_path, "w")
        self.process = subprocess.Popen(
            [str(APP / "Contents/MacOS" / APP.stem), "-ApplePersistenceIgnoreState", "YES"],
            stdin=subprocess.DEVNULL, stdout=self.log, stderr=subprocess.STDOUT,
            start_new_session=True, env=dict(os.environ, RC_AGENT_SOCKET=self.socket))
        try:
            self._handshake(log_path)
        except BaseException:
            self.stop()
            raise

    def _handshake(self, log_path):
        deadline = time.monotonic() + 60
        while True:
            if self.process.poll() is not None:
                raise RuntimeError(f"Frame Job exited; see {log_path}")
            try:
                self._request("initialize", {
                    "protocolVersion": "2025-06-18", "capabilities": {},
                    "clientInfo": {"name": "feature-video", "version": "1"}})
                break
            except OSError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(0.2)
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.stop()

    def _post(self, body):
        headers = {"Content-Type": "application/json",
                   "Accept": "application/json, text/event-stream"}
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        connection = _UnixConnection(self.socket, 900)
        try:
            connection.request("POST", "/mcp", body=json.dumps(body).encode(), headers=headers)
            response = connection.getresponse()
            self.session = response.getheader("Mcp-Session-Id") or self.session
            raw, status = response.read().decode(), response.status
        finally:
            connection.close()
        if status >= 400:
            raise RuntimeError(f"Frame Job HTTP {status}: {raw[:300]}")
        for line in raw.splitlines():
            if line.startswith("data:"):
                return json.loads(line[5:])
        return json.loads(raw) if raw.strip() else None

    def _request(self, method, params):
        self.serial += 1
        answer = self._post({"jsonrpc": "2.0", "id": self.serial, "method": method,
                             "params": params})
        if answer is None or "error" in answer:
            raise RuntimeError(f"{method}: {answer}")
        return answer["result"]

    def call(self, tool, **arguments):
        result = self._request("tools/call", {"name": tool, "arguments": arguments})
        text = "".join(c.get("text", "") for c in result.get("content", []))
        if result.get("isError"):
            raise ToolError(f"{tool}: {text}")
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text

    def track(self, name, below=False):
        return self.call("add_track", name=name, **({"index": 0} if below else {}))["new_tracks"][0]

    def media(self, track, path, at):
        media = self.call("import_media", path=str(path))["media"]
        return self.call("add_clip", track=track, media=media, at=ticks(at))["new_clips"][0]

    def export(self, **arguments):
        job = self.call("export", **arguments)
        while True:
            state = self.call("export_status", export_id=job["export_id"])
            if state["status"] == "done":
                return state
            if state["status"] in ("failed", "cancelled"):
                raise SystemExit(f"export {state['status']}: {state.get('reason')}")
            time.sleep(0.5)

    def stop(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                self.process.kill()
        self.log.close()
        shutil.rmtree(self.folder, ignore_errors=True)
