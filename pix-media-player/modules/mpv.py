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
# metadata() reads tags in pure Python, locally: ID3v2 (mp3), Vorbis
# comments (flac, Ogg Vorbis, Opus) and MP4 ilst atoms (m4a/mp4).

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
        """Title and artist, straight out of the file's own tags.

        Pure Python readers, no libraries, no network: ID3v2 for mp3,
        VORBIS_COMMENT for flac, Ogg Vorbis/Opus comment headers, and
        the ilst atoms of mp4/m4a. An unknown or tagless file answers
        {} — the player then falls back to the file name."""
        ext = os.path.splitext(path)[1].lower()
        try:
            if ext == ".mp3":
                return _read_id3(path)
            if ext == ".flac":
                return _read_flac(path)
            if ext in (".ogg", ".oga", ".opus"):
                return _read_ogg(path)
            if ext in (".m4a", ".m4b", ".mp4"):
                return _read_mp4(path)
        except Exception:
            # A tag we cannot read is not an error: the file plays, the
            # name is shown instead. Never raise into the UI.
            return {}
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


# ----------------------------------------------------------------------
# Tag readers for the formats people's libraries are actually in.
# All three follow the same shape: find the tag container, pull out
# TITLE and ARTIST, return {} for anything missing or malformed.
# ----------------------------------------------------------------------
def _vorbis_fields(data):
    """Parse a Vorbis-comment payload: vendor length + vendor string,
    then a count and that many length-prefixed KEY=value fields. This
    is the same layout inside flac, Ogg Vorbis and Opus."""
    out = {}
    pos = 0
    if len(data) < 4:
        return out
    vendor_len = struct.unpack_from("<I", data, pos)[0]
    pos += 4 + vendor_len
    if pos + 4 > len(data):
        return out
    count = struct.unpack_from("<I", data, pos)[0]
    pos += 4
    for _ in range(min(count, 512)):
        if pos + 4 > len(data):
            break
        field_len = struct.unpack_from("<I", data, pos)[0]
        pos += 4
        if field_len > len(data) - pos:
            break
        field = data[pos : pos + field_len]
        pos += field_len
        key, sep, value = field.partition(b"=")
        if not sep:
            continue
        key = key.strip().upper()
        if key not in (b"TITLE", b"ARTIST"):
            continue
        text = value.decode("utf-8", "replace").strip("\x00").strip()
        if text:
            out["title" if key == b"TITLE" else "artist"] = text
    return out


def _read_flac(path):
    """FLAC metadata blocks: walk to the VORBIS_COMMENT (type 4) block.
    Tags sit at the head of the file, so this never reads the audio."""
    with open(path, "rb") as fh:
        if fh.read(4) != b"fLaC":
            return {}
        while True:
            head = fh.read(4)
            if len(head) < 4:
                return {}
            last = bool(head[0] & 0x80)
            block_type = head[0] & 0x7F
            length = int.from_bytes(head[1:4], "big")
            if block_type == 4:
                return _vorbis_fields(fh.read(length))
            if block_type == 127:
                return {}
            fh.seek(length, 1)
            if last:
                return {}


def _read_ogg(path):
    """Walk Ogg pages, reassemble packets, and stop at the comment
    header: "\x03vorbis" for Vorbis, "OpusTags" for Opus."""
    with open(path, "rb") as fh:
        data = fh.read(512 * 1024)  # comment headers live at the head
    if not data.startswith(b"OggS"):
        return {}
    pos = 0
    packet = b""
    while pos + 27 <= len(data):
        if data[pos : pos + 4] != b"OggS":
            nxt = data.find(b"OggS", pos + 1)
            if nxt < 0:
                break
            pos = nxt
            continue
        segments = data[pos + 26]
        table = data[pos + 27 : pos + 27 + segments]
        if len(table) < segments:
            break
        body_start = pos + 27 + segments
        body_len = sum(table)
        body = data[body_start : body_start + body_len]
        if len(body) < body_len:
            break  # truncated page: nothing more to read honestly
        offset = 0
        for seg in table:
            packet += body[offset : offset + seg]
            offset += seg
            if seg < 255:
                if packet.startswith(b"\x03vorbis"):
                    return _vorbis_fields(packet[7:])
                if packet.startswith(b"OpusTags"):
                    return _vorbis_fields(packet[8:])
                packet = b""
        pos = body_start + body_len
    return {}


_MP4_CONTAINERS = (b"moov", b"udta", b"meta", b"ilst")


def _mp4_atoms(fh, start, end):
    """Yield (type, data_start, data_end) for the atoms in [start, end).
    Understands 64-bit sizes, size 0 (to end of parent) and skips junk
    instead of trusting it."""
    pos = start
    while pos + 8 <= end:
        fh.seek(pos)
        head = fh.read(8)
        if len(head) < 8:
            return
        size = int.from_bytes(head[:4], "big")
        atom_type = head[4:8]
        header = 8
        if size == 1:
            extra = fh.read(8)
            if len(extra) < 8:
                return
            size = int.from_bytes(extra, "big")
            header = 16
        elif size == 0:
            size = end - pos
        if size < header:
            return
        data_start = pos + header
        data_end = min(pos + size, end)
        yield atom_type, data_start, data_end
        pos = pos + size


def _mp4_find_ilst(fh, start, end, depth=0):
    """Depth-first hunt for the ilst box inside moov/udta/meta."""
    if depth > 8:
        return None
    for atom_type, data_start, data_end in _mp4_atoms(fh, start, end):
        if atom_type == b"ilst":
            return (data_start, data_end)
        if atom_type in _MP4_CONTAINERS:
            child_start = data_start + 4 if atom_type == b"meta" else data_start
            found = _mp4_find_ilst(fh, child_start, data_end, depth + 1)
            if found is not None:
                return found
    return None


def _read_mp4(path):
    """MP4/M4A tags: ilst items "\xa9nam" (title) and "\xa9ART" (artist),
    each holding a data atom whose text follows an 8-byte type/locale
    header. moov may sit at either end of the file, so this seeks."""
    with open(path, "rb") as fh:
        fh.seek(0, 2)
        size = fh.tell()
        box = _mp4_find_ilst(fh, 0, size)
        if box is None:
            return {}
        out = {}
        wanted = {b"\xa9nam": "title", b"\xa9ART": "artist"}
        for atom_type, data_start, data_end in _mp4_atoms(fh, box[0], box[1]):
            key = wanted.get(atom_type)
            if key is None:
                continue
            for inner_type, inner_start, inner_end in _mp4_atoms(
                    fh, data_start, data_end):
                if inner_type != b"data":
                    continue
                fh.seek(inner_start)
                payload = fh.read(min(inner_end - inner_start, 4096))
                if len(payload) <= 8:
                    continue
                text = payload[8:].decode("utf-8", "replace").strip("\x00").strip()
                if text:
                    out[key] = text
        return out

