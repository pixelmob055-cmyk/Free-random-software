# Pix Media Player — engine module: mpv
# The playback backend. Talks to a private mpv process through its JSON IPC
# unix socket (a local file socket — NOT a network connection; the privacy
# promise is safe). mpv runs with --no-video: this is a music player.
#
# Contract (from the spec): play(path), pause(), resume(), stop(),
# seek(delta), set_volume(n), set_speed(x), position(), duration(),
# metadata(path). Two small, documented extensions: play() takes an
# optional start= seconds offset (used by Resume), and poll() returns
# "ended" once when the current track finishes (used for auto-advance).

import json
import os
import shutil
import socket
import struct
import subprocess
import tempfile
import threading

KIND = "engine"
NAME = "mpv"

MISSING_MESSAGE = "pix-media-player: mpv is not installed — install it with: sudo pacman -S mpv"


def available():
    """(ok, message) — can this engine run on this machine?"""
    if shutil.which("mpv"):
        return True, ""
    return False, MISSING_MESSAGE


def create():
    return MpvBackend()


class _Ipc:
    """One JSON-lines conversation with mpv over its unix socket."""

    def __init__(self, sock_path):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.connect(sock_path)
        self.sock.settimeout(5.0)
        self._buf = b""
        self._lock = threading.Lock()
        self._replies = {}
        self._next_id = 0
        self._ended = False
        self._closed = False
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()

    def _read_loop(self):
        try:
            while not self._closed:
                chunk = self.sock.recv(65536)
                if not chunk:
                    break
                self._buf += chunk
                while b"\n" in self._buf:
                    line, self._buf = self._buf.split(b"\n", 1)
                    self._handle(line)
        except OSError:
            pass

    def _handle(self, line):
        try:
            msg = json.loads(line.decode("utf-8", "replace"))
        except ValueError:
            return
        if msg.get("event") == "end-file":
            # mpv fires end-file for more than a natural finish: reason
            # "stop" when a loadfile replaces the playing track, "quit",
            # "redirect". Only a true end ("eof") — or a file that died
            # trying ("error") — may count as the track ending. Counting
            # "stop" made every track change plant the next skip, and the
            # player cycled through songs on its own (the v1.0.0 bug).
            if msg.get("reason") in ("eof", "error"):
                self._ended = True
        rid = msg.get("request_id")
        if rid is not None:
            self._replies[rid] = msg

    def command(self, *args):
        with self._lock:
            self._next_id += 1
            rid = self._next_id
            payload = {"command": list(args), "request_id": rid}
            try:
                self.sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))
            except OSError:
                return None
            import time

            deadline = time.time() + 4.0
            while time.time() < deadline:
                if rid in self._replies:
                    return self._replies.pop(rid)
                time.sleep(0.01)
            return None

    def get(self, prop):
        reply = self.command("get_property", prop)
        if reply and reply.get("error") == "success":
            return reply.get("data")
        return None

    def take_ended(self):
        ended = self._ended
        self._ended = False
        return ended

    def close(self):
        self._closed = True
        try:
            self.sock.close()
        except OSError:
            pass


class MpvBackend:
    def __init__(self):
        self._proc = None
        self._ipc = None
        self._sock_path = None
        self._paused = False

    # -- lifecycle ------------------------------------------------------
    def _ensure_started(self):
        if self._ipc is not None:
            return
        self._sock_path = os.path.join(
            tempfile.gettempdir(), "pix-media-player-mpv-%d.sock" % os.getpid()
        )
        try:
            os.unlink(self._sock_path)
        except OSError:
            pass
        self._proc = subprocess.Popen(
            [
                "mpv",
                "--idle=yes",
                "--no-video",
                "--really-quiet",
                "--input-ipc-server=" + self._sock_path,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        import time

        for _ in range(100):
            if os.path.exists(self._sock_path):
                break
            time.sleep(0.05)
        self._ipc = _Ipc(self._sock_path)

    def shutdown(self):
        if self._ipc is not None:
            try:
                self._ipc.command("quit")
            except Exception:
                pass
            self._ipc.close()
            self._ipc = None
        if self._proc is not None:
            try:
                self._proc.wait(timeout=2)
            except Exception:
                try:
                    self._proc.kill()
                except Exception:
                    pass
            self._proc = None
        if self._sock_path:
            try:
                os.unlink(self._sock_path)
            except OSError:
                pass
            self._sock_path = None

    # -- the contract ---------------------------------------------------
    def play(self, path, start=0):
        self._ensure_started()
        # Drop any end signal left over from the previous track, so it
        # can never be mistaken for this track finishing.
        self._ipc.take_ended()
        if start and start > 0:
            self._ipc.command("loadfile", path, "replace", {"start": str(start)})
        else:
            self._ipc.command("loadfile", path, "replace")
        self._ipc.command("set_property", "pause", False)
        self._paused = False

    def pause(self):
        if self._ipc is not None:
            self._ipc.command("set_property", "pause", True)
            self._paused = True

    def resume(self):
        if self._ipc is not None:
            self._ipc.command("set_property", "pause", False)
            self._paused = False

    def stop(self):
        if self._ipc is not None:
            self._ipc.command("stop")
            self._paused = False

    def seek(self, delta):
        if self._ipc is not None:
            self._ipc.command("seek", float(delta), "relative")

    def set_volume(self, n):
        if self._ipc is not None:
            self._ipc.command("set_property", "volume", int(n))

    def set_speed(self, x):
        if self._ipc is not None:
            self._ipc.command("set_property", "speed", float(x))

    def position(self):
        # A slow or missing answer means "unknown", never an error and
        # never a finished track — IPC trouble is swallowed here.
        if self._ipc is None:
            return None
        try:
            val = self._ipc.get("time-pos")
            return float(val) if val is not None else None
        except Exception:
            return None

    def duration(self):
        if self._ipc is None:
            return None
        try:
            val = self._ipc.get("duration")
            return float(val) if val is not None else None
        except Exception:
            return None

    def is_paused(self):
        if self._ipc is None:
            return self._paused
        val = self._ipc.get("pause")
        return bool(val) if val is not None else self._paused

    def poll(self):
        if self._ipc is not None and self._ipc.take_ended():
            return "ended"
        return None

    # -- metadata (read from inside the file itself; always local) -----
    def metadata(self, path):
        if path.lower().endswith(".mp3"):
            return _read_id3(path)
        return {}


def _read_id3(path):
    """Minimal ID3v2 title/artist reader. Returns {} on any problem."""
    try:
        with open(path, "rb") as fh:
            data = fh.read(512 * 1024)
    except OSError:
        return {}
    if len(data) < 10 or data[:3] != b"ID3":
        return {}
    version = data[3]
    size = 0
    for byte in data[6:10]:
        size = (size << 7) | (byte & 0x7F)
    body = data[10 : 10 + size]
    out = {}
    pos = 0
    frame_header = 10 if version >= 3 else 6
    while pos + frame_header <= len(body):
        frame_id = body[pos : pos + 4].decode("latin-1", "replace")
        if not frame_id.strip("\x00"):
            break
        if version >= 3:
            frame_size = struct.unpack(">I", body[pos + 4 : pos + 8])[0]
        else:
            frame_size = int.from_bytes(body[pos + 3 : pos + 6], "big")
        payload = body[pos + frame_header : pos + frame_header + frame_size]
        if frame_id in ("TIT2", "TPE1") and payload:
            text = _decode_id3_text(payload)
            if text:
                out["title" if frame_id == "TIT2" else "artist"] = text
        if frame_size <= 0:
            break
        pos += frame_header + frame_size
    return out


def _decode_id3_text(payload):
    encoding = payload[0]
    raw = payload[1:]
    try:
        if encoding == 0:
            return raw.decode("latin-1").strip("\x00").strip()
        if encoding == 1:
            return raw.decode("utf-16").strip("\x00").strip()
        if encoding == 2:
            return raw.decode("utf-16-be").strip("\x00").strip()
        return raw.decode("utf-8", "replace").strip("\x00").strip()
    except (UnicodeDecodeError, LookupError):
        return ""
