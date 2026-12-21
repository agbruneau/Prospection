#!/usr/bin/env python3
"""
HORIZON AGENTIQUE & RAPPORT DE RECHERCHE — Suite QA indépendante du pack `publication/`

Vérifie de bout en bout (sans jamais modifier les fichiers de production) :
1. Rapport Word révisé (`publication/rapport/*.docx`) & PDF (`publication/rapport/rapport.pdf`) :
   - Intégrité ZIP/OOXML, relations et 0 perte de texte vs `.docx` source
   - Parité : 9 chapitres, 59 tableaux, 9 figures, 288 références, 4 annexes
   - Contrôle PDF via PyMuPDF : 0 page blanche, 0 débordement hors marge/cadre,
     9/9 images rendues, 0 titre orphelin en bas de page, continuité tableaux multi-pages
   - Rendu PNG de >= 6 pages clés pour inspection visuelle
2. Rapport HTML (`publication/rapport/rapport.html`) dans Chrome réel (CDP, HTTP ET `file:///`) :
   - 0 erreur console/JS, 9/9 images chargées, 59 tableaux, parité textuelle
   - Justification gauche-droite + césure française (`lang="fr"`, `justify`, `hyphens: auto`)
     sur le corps de texte, absente des titres et tableaux
   - Tests interactifs : TDM latérale + scrollspy, recherche mot-clé, lightbox `<dialog>`,
     saut citation `[1]` -> Références, `@media print`, réactivité 1440×900 / 1280×800 / 800×900
3. Portail unifié (`publication/index.html`) et autonomie complète de `publication/` :
   - Tous les liens relatifs et actifs (`magazine/`, `rapport/`) existent, restent confinés
     dans `publication/` et répondent HTTP 200 OK + `file:///`
   - Rendu Chrome réel 0 erreur console, 0 image cassée, 0 débordement sur 3 viewports
   - Captures PNG de `index.html`, `rapport.html` et pages clés de `rapport.pdf`

Usage:
    python publication/tools/verify_publication.py --pub-dir publication --source Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx --render-dir <scratch_dir> --brain-dir <brain_dir>
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import functools
import hashlib
import http.server
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import pymupdf
from PIL import Image

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
DOCX_FILENAME = "Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx"

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"w": W_NS, "a": A_NS, "r": R_NS, "rel": REL_NS}


# ---------------------------------------------------------------------------
# Local Static HTTP Server
# ---------------------------------------------------------------------------

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        pass


class QuietThreadingHTTPServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True

    def handle_error(self, request: Any, client_address: Any) -> None:
        exc_type, _, _ = sys.exc_info()
        if exc_type in (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            return
        super().handle_error(request, client_address)


class LocalStaticServer:
    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir.resolve()
        self._srv: http.server.ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.port: int = 0

    def __enter__(self) -> "LocalStaticServer":
        handler = functools.partial(QuietHandler, directory=str(self.root_dir))
        self._srv = QuietThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.port = self._srv.server_address[1]
        self._thread = threading.Thread(target=self._srv.serve_forever, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *args: Any) -> None:
        if self._srv:
            self._srv.shutdown()
            self._srv.server_close()


# ---------------------------------------------------------------------------
# Minimal Stdlib RFC 6455 WebSocket Client for Chrome DevTools Protocol
# ---------------------------------------------------------------------------

class SimpleWS:
    def __init__(self, ws_url: str, timeout: float = 30.0) -> None:
        parsed = urllib.parse.urlparse(ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query

        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)

        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))

        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("WebSocket handshake closed prematurely")
            buf += chunk
        header_part, self._extra = buf.split(b"\r\n\r\n", 1)
        status_line = header_part.split(b"\r\n", 1)[0].decode("ascii", errors="replace")
        if "101" not in status_line:
            raise ConnectionError(f"WebSocket handshake failed: {status_line}")

        expected_accept = base64.b64encode(
            hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")).digest()
        ).decode("ascii")
        if expected_accept.encode("ascii") not in header_part:
            raise ConnectionError("WebSocket Sec-WebSocket-Accept mismatch")

    def _recv_exact(self, n: int) -> bytes:
        chunks = []
        if self._extra:
            take = min(n, len(self._extra))
            chunks.append(self._extra[:take])
            self._extra = self._extra[take:]
            n -= take
        while n > 0:
            data = self.sock.recv(min(n, 65536))
            if not data:
                raise ConnectionError("WebSocket connection closed while reading")
            chunks.append(data)
            n -= len(data)
        return b"".join(chunks)

    def send_text(self, text: str) -> None:
        self._send_frame(0x1, text.encode("utf-8"))

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        header = bytearray([0x80 | (opcode & 0x0F)])
        length = len(payload)
        mask_bit = 0x80
        if length < 126:
            header.append(mask_bit | length)
        elif length < 65536:
            header.append(mask_bit | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(mask_bit | 127)
            header.extend(struct.pack("!Q", length))
        mask = os.urandom(4)
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def recv_text(self, timeout: float | None = None) -> str:
        old_timeout = self.sock.gettimeout()
        if timeout is not None:
            self.sock.settimeout(timeout)
        try:
            fragments: list[bytes] = []
            while True:
                b1, b2 = self._recv_exact(2)
                fin = bool(b1 & 0x80)
                opcode = b1 & 0x0F
                masked = bool(b2 & 0x80)
                length = b2 & 0x7F
                if length == 126:
                    length = struct.unpack("!H", self._recv_exact(2))[0]
                elif length == 127:
                    length = struct.unpack("!Q", self._recv_exact(8))[0]
                mask = self._recv_exact(4) if masked else b""
                payload = self._recv_exact(length) if length else b""
                if masked:
                    payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
                if opcode == 0x8:
                    raise ConnectionError("WebSocket closed by server")
                if opcode == 0x9:
                    self._send_frame(0xA, payload)
                    continue
                if opcode == 0xA:
                    continue
                fragments.append(payload)
                if fin:
                    return b"".join(fragments).decode("utf-8", errors="replace")
        finally:
            if timeout is not None:
                self.sock.settimeout(old_timeout)

    def close(self) -> None:
        try:
            self._send_frame(0x8, b"")
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Chrome CDP Driver
# ---------------------------------------------------------------------------

def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _prepare_chrome_profile() -> tempfile.TemporaryDirectory[str]:
    td = tempfile.TemporaryDirectory(prefix="pub_qa_cdp_")
    local_app = os.environ.get("LOCALAPPDATA")
    if local_app:
        src_hyph = Path(local_app) / "Google" / "Chrome" / "User Data" / "hyphen-data"
        if src_hyph.is_dir():
            try:
                shutil.copytree(src_hyph, Path(td.name) / "hyphen-data")
            except OSError:
                pass
    return td


class ChromeCDP:
    def __init__(self, chrome_path: str = CHROME_PATH, width: int = 1440, height: int = 900) -> None:
        self.chrome_path = chrome_path
        self.init_width = width
        self.init_height = height
        self.port = _pick_free_port()
        self.profile_dir: tempfile.TemporaryDirectory[str] | None = None
        self.proc: subprocess.Popen[bytes] | None = None
        self.ws: SimpleWS | None = None
        self._next_id = 1
        self.console_errors: list[dict[str, Any]] = []
        self.js_exceptions: list[dict[str, Any]] = []
        self.log_errors: list[dict[str, Any]] = []
        self.events: list[dict[str, Any]] = []

    def __enter__(self) -> "ChromeCDP":
        self.profile_dir = _prepare_chrome_profile()
        cmd = [
            self.chrome_path,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-extensions",
            "--disable-dev-shm-usage",
            "--disable-background-networking",
            "--no-first-run",
            "--no-default-browser-check",
            "--allow-file-access-from-files",
            f"--window-size={self.init_width},{self.init_height}",
            f"--user-data-dir={self.profile_dir.name}",
            f"--remote-debugging-port={self.port}",
            "about:blank",
        ]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ws_url = self._wait_for_target_ws()
        self.ws = SimpleWS(ws_url, timeout=45.0)
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Log.enable")
        self.set_viewport(self.init_width, self.init_height)
        return self

    def __exit__(self, *args: Any) -> None:
        if self.ws:
            self.ws.close()
            self.ws = None
        if self.proc:
            try:
                self.proc.terminate()
                self.proc.wait(timeout=5)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass
            self.proc = None
        if self.profile_dir:
            try:
                self.profile_dir.cleanup()
            except Exception:
                pass
            self.profile_dir = None

    def _wait_for_target_ws(self, timeout: float = 15.0) -> str:
        deadline = time.time() + timeout
        last_err: Exception | None = None
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/list", timeout=2.0) as resp:
                    targets = json.loads(resp.read().decode("utf-8"))
                for t in targets:
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        return t["webSocketDebuggerUrl"]
            except Exception as e:
                last_err = e
            time.sleep(0.15)
        raise RuntimeError(f"Chrome CDP endpoint failed to start on port {self.port}: {last_err}")

    def clear_errors(self) -> None:
        self.console_errors.clear()
        self.js_exceptions.clear()
        self.log_errors.clear()

    def _record_event(self, msg: dict[str, Any]) -> None:
        method = msg.get("method", "")
        params = msg.get("params", {})
        self.events.append(msg)
        if method == "Runtime.consoleAPICalled":
            if params.get("type") == "error":
                args_txt = " ".join(
                    str(a.get("value", a.get("description", ""))) for a in params.get("args", [])
                )
                self.console_errors.append({"type": "console.error", "text": args_txt})
        elif method == "Runtime.exceptionThrown":
            det = params.get("exceptionDetails", {})
            exc = det.get("exception", {})
            self.js_exceptions.append({
                "text": det.get("text", ""),
                "description": exc.get("description", ""),
                "line": det.get("lineNumber"),
                "col": det.get("columnNumber"),
            })
        elif method == "Log.entryAdded":
            entry = params.get("entry", {})
            if entry.get("level") == "error":
                url = str(entry.get("url") or "")
                txt = str(entry.get("text") or "")
                # Ignore benign missing /favicon.ico 404 from local Python HTTP server
                if "favicon.ico" in url or "favicon.ico" in txt:
                    return
                self.log_errors.append({
                    "source": entry.get("source"),
                    "text": txt,
                    "url": url,
                })

    def send(self, method: str, params: dict[str, Any] | None = None, timeout: float = 45.0) -> dict[str, Any]:
        assert self.ws is not None
        req_id = self._next_id
        self._next_id += 1
        payload: dict[str, Any] = {"id": req_id, "method": method}
        if params is not None:
            payload["params"] = params
        self.ws.send_text(json.dumps(payload))
        deadline = time.time() + timeout
        while True:
            rem = max(0.1, deadline - time.time())
            raw = self.ws.recv_text(timeout=rem)
            msg = json.loads(raw)
            if "id" in msg and msg["id"] == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP error for {method}: {msg['error']}")
                return msg.get("result", {})
            else:
                self._record_event(msg)

    def drain_events(self, duration: float = 0.2) -> None:
        assert self.ws is not None
        deadline = time.time() + duration
        while time.time() < deadline:
            rem = max(0.02, deadline - time.time())
            try:
                raw = self.ws.recv_text(timeout=rem)
                msg = json.loads(raw)
                if "method" in msg:
                    self._record_event(msg)
            except (socket.timeout, TimeoutError):
                break

    def set_viewport(self, width: int, height: int, dpr: float = 1.0) -> None:
        self.send(
            "Emulation.setDeviceMetricsOverride",
            {"width": width, "height": height, "deviceScaleFactor": dpr, "mobile": False},
        )
        self.eval_js("window.dispatchEvent(new Event('resize')); true;")
        self.drain_events(0.15)

    def navigate(self, url: str, wait_ready: bool = True) -> None:
        self.events.clear()
        self.send("Page.navigate", {"url": url})
        deadline = time.time() + 25.0
        loaded = False
        while time.time() < deadline:
            if any(e.get("method") == "Page.loadEventFired" for e in self.events):
                loaded = True
                break
            self.drain_events(0.1)
        if not loaded:
            for _ in range(50):
                if self.eval_js("document.readyState") == "complete":
                    break
                time.sleep(0.1)
        if wait_ready:
            self.eval_js_async(
                """
                (async () => {
                  const waitTimeout = ms => new Promise(r => setTimeout(r, ms));
                  try { await Promise.race([document.fonts.ready, waitTimeout(4000)]); } catch (e) {}
                  const imgs = [...document.querySelectorAll('img')].filter(i => !i.closest('dialog') && (i.getAttribute('src') || '').trim());
                  for (const i of imgs) {
                    if (i.loading === 'lazy') i.loading = 'eager';
                  }
                  await Promise.race([
                    Promise.all(imgs.map(i => i.complete ? Promise.resolve() : new Promise(r => { i.addEventListener('load', r, {once: true}); i.addEventListener('error', r, {once: true}); }))),
                    waitTimeout(6000),
                  ]);
                  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
                  return true;
                })()
                """
            )
            self.drain_events(0.25)

    def eval_js(self, expr: str) -> Any:
        res = self.send(
            "Runtime.evaluate",
            {"expression": expr, "returnByValue": True, "awaitPromise": False},
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS eval error: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def eval_js_async(self, expr: str, timeout: float = 30.0) -> Any:
        res = self.send(
            "Runtime.evaluate",
            {"expression": expr, "returnByValue": True, "awaitPromise": True},
            timeout=timeout,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS async eval error: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def press_key(self, key: str, code: str, key_code: int) -> None:
        self.send("Input.dispatchKeyEvent", {"type": "keyDown", "key": key, "code": code, "windowsVirtualKeyCode": key_code})
        self.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": key, "code": code, "windowsVirtualKeyCode": key_code})
        self.drain_events(0.1)

    def screenshot(self, out_path: Path, full_page: bool = False) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        params: dict[str, Any] = {"format": "png"}
        if full_page:
            params["captureBeyondViewport"] = True
        res = self.send("Page.captureScreenshot", params, timeout=30.0)
        data = base64.b64decode(res["data"])
        out_path.write_bytes(data)


# ---------------------------------------------------------------------------
# Helpers: Text Normalization & DOCX Extraction
# ---------------------------------------------------------------------------

def norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def count_words(text: str) -> int:
    return len(re.findall(r"\S+", text or ""))


def p_text(el: ET.Element) -> str:
    parts: list[str] = []
    for node in el.iter():
        tag = node.tag.split("}")[-1]
        if tag == "t" and node.text:
            parts.append(node.text)
        elif tag == "tab":
            parts.append(" ")
        elif tag in ("br", "cr"):
            parts.append(" ")
    return "".join(parts)


def is_toc_style(style_name: str | None) -> bool:
    if not style_name:
        return False
    return (
        style_name.startswith("TM")
        or style_name.startswith("TOC")
        or "Tabledesfigures" in style_name
        or "Tabledesillustrations" in style_name
        or style_name in ("ArxivFrontHeading",)
    )


def parse_docx(docx_path: Path) -> dict[str, Any]:
    """Parse DOCX using zipfile + xml.etree.ElementTree (zero external XML deps)."""
    info: dict[str, Any] = {
        "path": str(docx_path),
        "exists": docx_path.is_file(),
        "valid_zip": False,
        "xml_errors": [],
        "broken_rels": [],
        "media_files": [],
        "blip_count": 0,
        "table_count": 0,
        "body_non_toc_words": 0,
        "toc_words": 0,
        "table_words": 0,
        "total_non_toc_words": 0,
        "total_all_words": 0,
        "headings_h1": [],
        "headings_h2": [],
        "headings_h3": [],
        "all_headings": [],
        "chapters_found": [],
        "annexes_found": [],
        "has_references_heading": False,
        "ref_numbers": [],
        "figure_captions": [],
        "body_non_toc_paragraphs": [],
        "table_texts": [],
        "data_table_headers": [],
        "ooxml_layout": {},
    }
    if not docx_path.is_file():
        return info

    try:
        with zipfile.ZipFile(docx_path, "r") as z:
            info["valid_zip"] = True
            names = set(z.namelist())
            info["media_files"] = sorted(n for n in names if n.startswith("word/media/"))

            # Validate all XML files in package
            for n in names:
                if n.endswith(".xml") or n.endswith(".rels"):
                    try:
                        ET.fromstring(z.read(n))
                    except ET.ParseError as e:
                        info["xml_errors"].append({"part": n, "error": str(e)})

            # Validate document relationships
            rels_map: dict[str, str] = {}
            if "word/_rels/document.xml.rels" in names:
                rels_root = ET.fromstring(z.read("word/_rels/document.xml.rels"))
                for rel in rels_root:
                    rid = rel.attrib.get("Id", "")
                    target = rel.attrib.get("Target", "")
                    mode = rel.attrib.get("TargetMode", "")
                    rels_map[rid] = target
                    if mode != "External" and target and not target.startswith("#"):
                        resolved = os.path.normpath(os.path.join("word", target)).replace("\\", "/")
                        if resolved not in names:
                            info["broken_rels"].append({"id": rid, "target": target, "resolved": resolved})

            doc = ET.fromstring(z.read("word/document.xml"))
            body = doc.find("w:body", NS)
            assert body is not None

            # Check blips & embed rIds
            blips = doc.findall(".//a:blip", NS)
            info["blip_count"] = len(blips)
            for b in blips:
                emb = b.attrib.get(f"{{{R_NS}}}embed")
                if emb and emb not in rels_map:
                    info["broken_rels"].append({"id": emb, "target": "MISSING_BLIP_REL"})

            # Layout settings
            auto_hyph = False
            if "word/settings.xml" in names:
                sroot = ET.fromstring(z.read("word/settings.xml"))
                ah = sroot.find("w:autoHyphenation", NS)
                if ah is not None:
                    val = ah.attrib.get(f"{{{W_NS}}}val", "1")
                    auto_hyph = val not in ("0", "false", "False")

            # Styles check (check style defaults for keepNext/jc)
            style_keep_next: dict[str, bool] = {}
            style_jc: dict[str, str] = {}
            if "word/styles.xml" in names:
                st_root = ET.fromstring(z.read("word/styles.xml"))
                for st in st_root.findall("w:style", NS):
                    sid = st.attrib.get(f"{{{W_NS}}}styleId", "")
                    ppr = st.find("w:pPr", NS)
                    if ppr is not None:
                        if ppr.find("w:keepNext", NS) is not None:
                            style_keep_next[sid] = True
                        jc = ppr.find("w:jc", NS)
                        if jc is not None:
                            style_jc[sid] = jc.attrib.get(f"{{{W_NS}}}val", "")

            tbls = body.findall(".//w:tbl", NS)
            info["table_count"] = len(tbls)

            justified_body_paras = 0
            total_prose_paras = 0
            headings_with_keep_next = 0
            total_headings = 0
            headings_justified = 0
            ref_set: set[int] = set()

            for ch in body:
                tag = ch.tag.split("}")[-1]
                if tag == "p":
                    ppr = ch.find("w:pPr", NS)
                    ps = ppr.find("w:pStyle", NS) if ppr is not None else None
                    st = ps.attrib.get(f"{{{W_NS}}}val") if ps is not None else "Normal"
                    txt = norm_ws(p_text(ch))
                    wc = count_words(txt)

                    if is_toc_style(st):
                        info["toc_words"] += wc
                        continue

                    if txt:
                        info["body_non_toc_paragraphs"].append(txt)
                    info["body_non_toc_words"] += wc

                    # Check alignment & keepNext
                    jc_el = ppr.find("w:jc", NS) if ppr is not None else None
                    jc_val = jc_el.attrib.get(f"{{{W_NS}}}val") if jc_el is not None else style_jc.get(st or "Normal", "")
                    has_kn = (ppr is not None and ppr.find("w:keepNext", NS) is not None) or style_keep_next.get(st or "", False)

                    if st in ("Titre1", "Titre2", "Titre3", "Heading1", "Heading2", "Heading3"):
                        total_headings += 1
                        if has_kn:
                            headings_with_keep_next += 1
                        if jc_val == "both":
                            headings_justified += 1
                        info["all_headings"].append({"style": st, "text": txt})
                        if st in ("Titre1", "Heading1"):
                            info["headings_h1"].append(txt)
                            m_ch = re.match(r"^([1-9])\s*[A-ZÉÈÊÀÂÎÔÙÇ]", txt)
                            if m_ch:
                                info["chapters_found"].append(int(m_ch.group(1)))
                            if re.search(r"Références", txt, re.I):
                                info["has_references_heading"] = True
                            m_an = re.match(r"^Annexe\s+([A-D])\b", txt, re.I)
                            if m_an:
                                info["annexes_found"].append(m_an.group(1).upper())
                        elif st in ("Titre2", "Heading2"):
                            info["headings_h2"].append(txt)
                        elif st in ("Titre3", "Heading3"):
                            info["headings_h3"].append(txt)
                    elif st == "Normal" and wc >= 25 and not re.match(r"^\[\d+\]", txt) and not re.match(r"^(Figure|Tableau)\s+\d+", txt):
                        total_prose_paras += 1
                        if jc_val == "both":
                            justified_body_paras += 1

                    m_ref = re.match(r"^\[(\d+)\]", txt)
                    if m_ref:
                        ref_set.add(int(m_ref.group(1)))
                    if re.match(r"^Figure\s+\d+\b", txt):
                        info["figure_captions"].append(txt)

                elif tag == "tbl":
                    t_txt = norm_ws(" ".join(p_text(p) for p in ch.findall(".//w:p", NS)))
                    info["table_words"] += count_words(t_txt)
                    info["table_texts"].append(t_txt)
                    trs = ch.findall("w:tr", NS)
                    if len(trs) >= 2:
                        first_cells = [norm_ws(" ".join(p_text(p) for p in tc.findall(".//w:p", NS))) for tc in trs[0].findall("w:tc", NS)]
                        if len(first_cells) >= 2:
                            hdr_str = norm_ws(" ".join(c for c in first_cells if c))
                            if len(hdr_str) >= 6:
                                info["data_table_headers"].append({
                                    "header": hdr_str,
                                    "first_cell": first_cells[0],
                                    "rows": len(trs),
                                    "cols": len(first_cells),
                                })

            # Check table formatting properties
            tbls_with_header = 0
            data_tables_count = len(info["data_table_headers"])
            rows_total = 0
            rows_with_cantsplit = 0
            dark_hdr_low_contrast_runs: list[dict[str, Any]] = []
            for ti, tbl in enumerate(tbls, 1):
                trs = tbl.findall("w:tr", NS)
                if trs:
                    first_trpr = trs[0].find("w:trPr", NS)
                    if first_trpr is not None and first_trpr.find("w:tblHeader", NS) is not None:
                        tbls_with_header += 1
                        for r in trs[0].findall(".//w:r", NS):
                            rtxt = "".join(t.text or "" for t in r.findall("w:t", NS)).strip()
                            if not rtxt:
                                continue
                            col_el = r.find("w:rPr/w:color", NS)
                            cval = col_el.attrib.get(f"{{{W_NS}}}val", "") if col_el is not None else ""
                            if cval and cval.upper() not in ("FFFFFF", "FAF8F4", "F1ECE2", "D4A24C", "E8D5A3", "B8E0E4"):
                                dark_hdr_low_contrast_runs.append({"table_idx": ti, "color": cval, "text": rtxt})
                for tr in trs:
                    rows_total += 1
                    trpr = tr.find("w:trPr", NS)
                    if trpr is not None and trpr.find("w:cantSplit", NS) is not None:
                        rows_with_cantsplit += 1

            # Check titlePg
            has_title_pg = bool(doc.findall(".//w:sectPr/w:titlePg", NS))

            info["ref_numbers"] = sorted(ref_set)
            info["chapters_found"] = sorted(set(info["chapters_found"]))
            info["annexes_found"] = sorted(set(info["annexes_found"]))
            info["total_non_toc_words"] = info["body_non_toc_words"] + info["table_words"]
            info["total_all_words"] = info["total_non_toc_words"] + info["toc_words"]
            info["ooxml_layout"] = {
                "auto_hyphenation": auto_hyph,
                "has_title_pg": has_title_pg,
                "total_prose_paras": total_prose_paras,
                "justified_body_paras": justified_body_paras,
                "justified_prose_ratio": round(justified_body_paras / total_prose_paras, 4) if total_prose_paras else 0.0,
                "total_headings": total_headings,
                "headings_with_keep_next": headings_with_keep_next,
                "headings_justified": headings_justified,
                "tables_with_tblHeader": tbls_with_header,
                "data_tables_count": data_tables_count,
                "table_rows_total": rows_total,
                "table_rows_with_cantSplit": rows_with_cantsplit,
                "dark_hdr_low_contrast_runs": dark_hdr_low_contrast_runs,
            }
    except zipfile.BadZipFile:
        info["valid_zip"] = False
    return info


# ---------------------------------------------------------------------------
# 1. Verify Revised DOCX + PDF
# ---------------------------------------------------------------------------

def verify_docx(src_info: dict[str, Any], rev_docx: Path) -> dict[str, Any]:
    rev = parse_docx(rev_docx)
    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: Any) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    add("docx_exists_and_valid_zip", rev["exists"] and rev["valid_zip"], {"exists": rev["exists"], "valid_zip": rev["valid_zip"]})
    add("docx_zero_xml_errors", len(rev["xml_errors"]) == 0, rev["xml_errors"][:5])
    add("docx_zero_broken_rels", len(rev["broken_rels"]) == 0, rev["broken_rels"][:5])

    # Word count & structural parity (allow tiny <=0.2% delta only if field/space normalization differs, but report exact!)
    src_body_w = src_info["body_non_toc_words"]
    rev_body_w = rev["body_non_toc_words"]
    src_tbl_w = src_info["table_words"]
    rev_tbl_w = rev["table_words"]
    src_tot_w = src_info["total_non_toc_words"]
    rev_tot_w = rev["total_non_toc_words"]

    # Compare normalized concatenated non-TOC body + table text (strip spaces/punctuation variance? Exact token match!)
    body_delta = rev_body_w - src_body_w
    tbl_delta = rev_tbl_w - src_tbl_w
    tot_delta = rev_tot_w - src_tot_w
    # Allow small word delta ONLY if caused by e.g. space inserted after chapter number ("1Introduction" -> "1 Introduction"),
    # verify character count without whitespace is identical (0 lost characters!)
    src_chars = len(re.sub(r"\s+", "", "".join(src_info["body_non_toc_paragraphs"] + src_info["table_texts"])))
    rev_chars = len(re.sub(r"\s+", "", "".join(rev["body_non_toc_paragraphs"] + rev["table_texts"])))
    char_loss = max(0, src_chars - rev_chars)

    add(
        "docx_zero_text_loss",
        char_loss == 0 and rev_tot_w >= src_tot_w and abs(tot_delta) <= 250,
        {
            "src_body_non_toc_words": src_body_w,
            "rev_body_non_toc_words": rev_body_w,
            "body_delta": body_delta,
            "src_table_words": src_tbl_w,
            "rev_table_words": rev_tbl_w,
            "table_delta": tbl_delta,
            "src_total_non_toc_words": src_tot_w,
            "rev_total_non_toc_words": rev_tot_w,
            "total_delta": tot_delta,
            "src_nonws_chars": src_chars,
            "rev_nonws_chars": rev_chars,
            "char_loss": char_loss,
        },
    )

    add("docx_9_chapters", rev["chapters_found"] == list(range(1, 10)), rev["chapters_found"])
    add("docx_59_tables", rev["table_count"] == 59, rev["table_count"])
    add("docx_9_figures", len(rev["media_files"]) == 9 and rev["blip_count"] == 9, {"media": len(rev["media_files"]), "blips": rev["blip_count"]})
    add("docx_288_references", rev["has_references_heading"] and len(rev["ref_numbers"]) == 288 and rev["ref_numbers"][0] == 1 and rev["ref_numbers"][-1] == 288, {"heading": rev["has_references_heading"], "count": len(rev["ref_numbers"])})
    add("docx_4_annexes", rev["annexes_found"] == ["A", "B", "C", "D"], rev["annexes_found"])

    lay = rev["ooxml_layout"]
    add("docx_layout_hyphenation_and_justify", lay.get("auto_hyphenation", False) and lay.get("justified_prose_ratio", 0) >= 0.85 and lay.get("headings_justified", 0) == 0, lay)
    add("docx_layout_keepNext_and_titlePg", lay.get("has_title_pg", False) and lay.get("headings_with_keep_next", 0) == lay.get("total_headings", 0) and lay.get("total_headings", 0) >= 90, {
        "has_title_pg": lay.get("has_title_pg"),
        "headings_with_keep_next": lay.get("headings_with_keep_next"),
        "total_headings": lay.get("total_headings"),
    })
    expected_data_tbls = lay.get("data_tables_count", 33)
    add("docx_layout_tables_cantSplit_and_tblHeader", lay.get("table_rows_with_cantSplit", 0) == lay.get("table_rows_total", 1) and lay.get("tables_with_tblHeader", 0) >= expected_data_tbls, {
        "tables_with_tblHeader": lay.get("tables_with_tblHeader"),
        "expected_data_tables": expected_data_tbls,
        "table_rows_with_cantSplit": lay.get("table_rows_with_cantSplit"),
        "table_rows_total": lay.get("table_rows_total"),
    })
    low_c = lay.get("dark_hdr_low_contrast_runs", [])
    add("docx_header_contrast_no_dark_runs", len(low_c) == 0, {"count": len(low_c), "samples": low_c[:10]})

    return {
        "passed": all(c["passed"] for c in checks),
        "checks": checks,
        "summary": {
            "total_non_toc_words": rev_tot_w,
            "tables": rev["table_count"],
            "figures": rev["blip_count"],
            "references": len(rev["ref_numbers"]),
            "chapters": len(rev["chapters_found"]),
            "annexes": len(rev["annexes_found"]),
        },
    }


def _clean_heading_for_match(h: str) -> str:
    # Remove leading numbers like "1", "1.1", "2.1.3", "Annexe A" for flexible PDF matching
    s = re.sub(r"^(?:Annexe\s+[A-D]|[1-9](?:\.\d+)*)\s*", "", h.strip(), flags=re.I)
    return re.sub(r"\s+", " ", s).strip().lower()


def verify_pdf(src_info: dict[str, Any], pdf_path: Path, render_dir: Path) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    rendered_pages: dict[str, str] = {}

    def add(name: str, passed: bool, detail: Any) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    if not pdf_path.is_file():
        add("pdf_exists", False, {"path": str(pdf_path)})
        return {"passed": False, "checks": checks, "rendered_pages": rendered_pages}

    doc = pymupdf.open(str(pdf_path))
    n_pages = len(doc)
    add("pdf_exists_and_opens", n_pages > 20, {"pages": n_pages, "size_bytes": pdf_path.stat().st_size})

    # Prepare normalized heading lookup from source DOCX
    known_headings: set[str] = set()
    heading_prefixes: list[tuple[str, str]] = []
    for h in src_info["all_headings"]:
        clean = _clean_heading_for_match(h["text"])
        if len(clean) >= 12:
            known_headings.add(clean[:50])
            heading_prefixes.append((h["style"], clean[:45]))

    blank_pages: list[int] = []
    out_of_frame_items: list[dict[str, Any]] = []
    orphan_headings: list[dict[str, Any]] = []
    figure_pages: list[dict[str, Any]] = []
    all_pdf_text_parts: list[str] = []

    page_for_cover = 1
    page_for_toc: int | None = None
    page_for_ch1: int | None = None
    page_for_big_table: int | None = None
    page_for_big_table_next: int | None = None
    page_for_figure: int | None = None
    page_for_refs: int | None = None
    page_for_annexe: int | None = None

    total_rendered_images = 0
    large_content_images = 0
    seen_img_instances: list[dict[str, Any]] = []
    # Known data table headers from source DOCX (for crash-free multi-page table header detection)
    known_tbl_headers: list[str] = []
    for th in src_info.get("data_table_headers", []):
        h_norm = re.sub(r"\s+", " ", th["header"]).strip().lower()
        if len(h_norm) >= 8:
            known_tbl_headers.append(h_norm)
    page_top_headers: dict[int, str] = {}
    page_any_headers: dict[int, list[str]] = {}
    multipage_table_breaks: list[dict[str, Any]] = []

    for idx in range(n_pages):
        pno = idx + 1
        page = doc[idx]
        rect = page.rect
        pw, ph = rect.width, rect.height
        raw_text = page.get_text("text") or ""
        norm_t = norm_ws(raw_text)
        all_pdf_text_parts.append(raw_text)

        # Images on page
        img_infos = page.get_image_info(xrefs=True)
        page_large_imgs = 0
        for im in img_infos:
            bbox = im.get("bbox", (0, 0, 0, 0))
            iw = bbox[2] - bbox[0]
            ih = bbox[3] - bbox[1]
            total_rendered_images += 1
            if iw >= 120 and ih >= 60:
                large_content_images += 1
                page_large_imgs += 1
                seen_img_instances.append({
                    "page": pno,
                    "w": round(iw, 1),
                    "h": round(ih, 1),
                    "bbox": [round(v, 1) for v in bbox],
                    "out_of_bounds": bbox[0] < -2 or bbox[2] > pw + 2 or bbox[1] < -2 or bbox[3] > ph + 2,
                })
        if page_large_imgs > 0:
            figure_pages.append({"page": pno, "count": page_large_imgs})
            if page_for_figure is None and pno > 2:
                page_for_figure = pno

        # Blank page check
        if len(norm_t) < 20 and page_large_imgs == 0:
            blank_pages.append(pno)

        # Key page identification for visual renders
        is_toc_pg = bool(re.search(r"\.{4,}\s*\d+", raw_text))
        if page_for_toc is None and pno > 1 and ("Table des matières" in raw_text or "SOMMAIRE" in raw_text.upper()):
            page_for_toc = pno
        if page_for_ch1 is None and pno > 2 and not is_toc_pg and re.search(r"1\.1\s+Problématique multisectorielle", raw_text):
            page_for_ch1 = pno
        if page_for_refs is None and pno > 20 and re.search(r"(?m)^\[1\]\s+", raw_text):
            page_for_refs = pno
        if page_for_annexe is None and pno > 20 and re.search(r"Annexe\s+A\b", raw_text) and "Conformité API arXiv" in raw_text:
            page_for_annexe = pno

        # Text blocks & out-of-frame / margin check + orphan heading check
        d = page.get_text("dict")
        content_blocks: list[dict[str, Any]] = []
        for blk in d.get("blocks", []):
            if blk.get("type") != 0:
                continue
            bx0, by0, bx1, by1 = blk["bbox"]
            lines_txt = []
            max_font_size = 0.0
            is_bold = False
            for ln in blk.get("lines", []):
                sp_txts = []
                for sp in ln.get("spans", []):
                    stxt = sp.get("text", "")
                    if stxt.strip():
                        sp_txts.append(stxt)
                        sz = float(sp.get("size", 0))
                        if sz > max_font_size:
                            max_font_size = sz
                        if "Bold" in sp.get("font", "") or (sp.get("flags", 0) & 16):
                            is_bold = True
                        sx0, sy0, sx1, sy1 = sp["bbox"]
                        # Check strict out-of-frame or extreme margin bleed (< 14 pt from page edge)
                        if sx0 < 10 or sx1 > pw - 10 or sy0 < 8 or sy1 > ph - 8:
                            out_of_frame_items.append({
                                "page": pno,
                                "bbox": [round(sx0, 1), round(sy0, 1), round(sx1, 1), round(sy1, 1)],
                                "page_size": [round(pw, 1), round(ph, 1)],
                                "text": stxt[:60],
                            })
                if sp_txts:
                    lines_txt.append("".join(sp_txts))
            btxt = norm_ws(" ".join(lines_txt))
            if not btxt:
                continue
            # Exclude running headers (y1 < 58) and running footers (y0 > ph - 58) from body flow
            if pno > 1 and (by1 < 58 or by0 > ph - 58):
                continue
            content_blocks.append({
                "y0": by0,
                "y1": by1,
                "x0": bx0,
                "x1": bx1,
                "text": btxt,
                "max_size": max_font_size,
                "is_bold": is_bold,
            })

        content_blocks.sort(key=lambda b: (b["y0"], b["x0"]))

        # Check for orphan heading at very bottom of page (pno > 1, skip TOC pages)
        if pno > 1 and content_blocks and page_large_imgs == 0:
            is_toc_page = bool(re.search(r"\.{4,}\s*\d+", raw_text))
            if not is_toc_page:
                last_blk = content_blocks[-1]
                clean_last = _clean_heading_for_match(last_blk["text"])
                # Must be in bottom 25% of page and match a known Titre1/2/3 heading (not a caption/table)
                if last_blk["y0"] > ph * 0.72 and len(clean_last) >= 12 and len(last_blk["text"]) <= 180:
                    for h_style, h_pref in heading_prefixes:
                        if clean_last.startswith(h_pref[:30]) or h_pref[:30] in clean_last:
                            # Make sure it's not a body paragraph that happens to mention the title
                            if last_blk["is_bold"] or last_blk["max_size"] >= 11.0 or len(last_blk["text"].split()) <= 24:
                                orphan_headings.append({
                                    "page": pno,
                                    "style": h_style,
                                    "y0": round(last_blk["y0"], 1),
                                    "y1": round(last_blk["y1"], 1),
                                    "page_h": round(ph, 1),
                                    "text": last_blk["text"][:100],
                                })
                                break

        # Crash-free multi-page table header repetition detection using content_blocks + known DOCX headers
        top_text = norm_ws(" ".join(b["text"] for b in content_blocks[:6] if b["y0"] < 170)).lower()
        all_body_lower = norm_ws(" ".join(b["text"] for b in content_blocks)).lower()
        matched_any: list[str] = []
        matched_top: str = ""
        for kh in known_tbl_headers:
            probe = kh[:40]
            if probe in all_body_lower:
                matched_any.append(kh)
            if not matched_top and probe in top_text:
                matched_top = kh
        page_any_headers[pno] = matched_any
        if matched_top:
            page_top_headers[pno] = matched_top
            if pno > 2 and matched_top in page_any_headers.get(pno - 1, []):
                multipage_table_breaks.append({
                    "from_page": pno - 1,
                    "to_page": pno,
                    "header_repeated": True,
                    "header": matched_top[:80],
                })
                if page_for_big_table is None and pno > 8:
                    page_for_big_table = pno - 1
                    page_for_big_table_next = pno

    full_pdf_text = "\n".join(all_pdf_text_parts)
    pdf_words = count_words(full_pdf_text)

    # Check 9 chapters, 288 refs, 4 annexes, 9 figures in PDF text
    pdf_refs = set(int(m.group(1)) for m in re.finditer(r"(?m)^\s*\[(\d{1,3})\]\s+\S", full_pdf_text))
    missing_refs = sorted(set(range(1, 289)) - pdf_refs)
    pdf_annexes = [a for a in ("A", "B", "C", "D") if re.search(rf"Annexe\s+{a}\b", full_pdf_text)]
    pdf_figs = [i for i in range(1, 10) if re.search(rf"Figure\s+{i}\b", full_pdf_text)]
    pdf_chapters = [i for i in range(1, 10) if re.search(rf"(?m)^(?:Chapitre\s+)?{i}\s+", full_pdf_text) or re.search(rf"{i}\.1\s+", full_pdf_text)]

    add("pdf_zero_blank_pages", len(blank_pages) == 0, {"blank_pages": blank_pages})
    add("pdf_zero_out_of_frame_text", len(out_of_frame_items) == 0, {"count": len(out_of_frame_items), "samples": out_of_frame_items[:10]})

    imgs_oob = [im for im in seen_img_instances if im["out_of_bounds"]]
    add("pdf_9_images_rendered", large_content_images >= 9 and len(imgs_oob) == 0, {
        "large_content_images": large_content_images,
        "total_images": total_rendered_images,
        "out_of_bounds": imgs_oob,
        "figure_pages": figure_pages,
    })
    add("pdf_zero_orphan_headings", len(orphan_headings) == 0, {"count": len(orphan_headings), "orphans": orphan_headings[:10]})

    # Content parity in PDF (PDF has headers/footers/TOC page nums, so words should be >= 95% of source non-TOC)
    src_tot_w = src_info["total_non_toc_words"]
    word_ratio = round(pdf_words / src_tot_w, 4) if src_tot_w else 0.0
    add("pdf_content_parity", word_ratio >= 0.96 and len(pdf_chapters) == 9 and len(missing_refs) == 0 and pdf_annexes == ["A", "B", "C", "D"] and len(pdf_figs) == 9, {
        "pdf_words": pdf_words,
        "src_non_toc_words": src_tot_w,
        "ratio": word_ratio,
        "chapters": pdf_chapters,
        "missing_refs_count": len(missing_refs),
        "missing_refs_sample": missing_refs[:10],
        "annexes": pdf_annexes,
        "figure_captions_found": pdf_figs,
    })

    # Multi-page table header check: confirm repeated headers actually occur across multi-page tables
    repeated_ok = [b for b in multipage_table_breaks if b["header_repeated"]]
    repeated_missing = [b for b in multipage_table_breaks if not b["header_repeated"]]
    add("pdf_multipage_table_headers", len(repeated_ok) >= 3 and len(repeated_missing) == 0, {
        "total_detected_breaks": len(multipage_table_breaks),
        "repeated_ok": len(repeated_ok),
        "samples": repeated_ok[:6],
        "missing_header_breaks": repeated_missing[:10],
    })

    # Render >= 6 key PDF pages to PNG for visual inspection
    render_dir.mkdir(parents=True, exist_ok=True)
    key_pages: list[tuple[str, int]] = [("p01_title", page_for_cover)]
    if page_for_toc:
        key_pages.append((f"p{page_for_toc:03d}_toc", page_for_toc))
    if page_for_ch1:
        key_pages.append((f"p{page_for_ch1:03d}_ch1_intro", page_for_ch1))
    if page_for_big_table:
        key_pages.append((f"p{page_for_big_table:03d}_table_start", page_for_big_table))
    if page_for_big_table_next:
        key_pages.append((f"p{page_for_big_table_next:03d}_table_cont", page_for_big_table_next))
    elif not page_for_big_table and n_pages > 15:
        key_pages.append(("p015_table_fallback", 15))
    if page_for_figure:
        key_pages.append((f"p{page_for_figure:03d}_figure", page_for_figure))
    if page_for_refs:
        key_pages.append((f"p{page_for_refs:03d}_references", page_for_refs))
    if page_for_annexe:
        key_pages.append((f"p{page_for_annexe:03d}_annexe", page_for_annexe))

    for label, pno in key_pages:
        if 1 <= pno <= n_pages:
            pix = doc[pno - 1].get_pixmap(matrix=pymupdf.Matrix(1.8, 1.8), alpha=False)
            out_png = render_dir / f"rapport_pdf_{label}.png"
            pix.save(str(out_png))
            rendered_pages[label] = str(out_png)

    doc.close()
    return {
        "passed": all(c["passed"] for c in checks),
        "checks": checks,
        "rendered_pages": rendered_pages,
        "summary": {
            "pages": n_pages,
            "pdf_words": pdf_words,
            "large_images": large_content_images,
            "orphan_headings": len(orphan_headings),
            "blank_pages": len(blank_pages),
            "out_of_frame": len(out_of_frame_items),
            "multipage_table_breaks": len(multipage_table_breaks),
        },
    }


# ---------------------------------------------------------------------------
# 2. Verify Interactive HTML Report (`publication/rapport/rapport.html`)
# ---------------------------------------------------------------------------

def verify_report_html(
    src_info: dict[str, Any],
    pub_dir: Path,
    base_http_url: str,
    render_dir: Path,
    brain_dir: Path | None,
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    screenshots: dict[str, str] = {}

    def add(name: str, passed: bool, detail: Any) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    html_path = pub_dir / "rapport" / "rapport.html"
    if not html_path.is_file():
        add("report_html_exists", False, {"path": str(html_path)})
        return {"passed": False, "checks": checks, "screenshots": screenshots}

    http_url = f"{base_http_url}/rapport/rapport.html"
    file_url = html_path.resolve().as_uri()

    with ChromeCDP(width=1440, height=900) as cdp:
        # ---- (A) Load over HTTP ----
        cdp.clear_errors()
        cdp.navigate(http_url)
        http_errors = {
            "console": list(cdp.console_errors),
            "exceptions": list(cdp.js_exceptions),
            "log": list(cdp.log_errors),
        }
        add("html_http_zero_console_errors", len(http_errors["console"]) == 0 and len(http_errors["exceptions"]) == 0 and len(http_errors["log"]) == 0, http_errors)

        # ---- (B) DOM Assets, Tables, Text Parity ----
        dom_stats = cdp.eval_js(
            """
            (() => {
              const lang = document.documentElement.getAttribute('lang') || '';
              const imgs = [...document.querySelectorAll('img')].map(i => ({
                src: i.getAttribute('src') || '',
                complete: i.complete,
                nw: i.naturalWidth,
                nh: i.naturalHeight,
                inDialog: !!i.closest('dialog'),
              }));
              const contentImgs = imgs.filter(i => !i.inDialog);
              const tables = document.querySelectorAll('table').length;
              const mainEl = document.querySelector('main, article, .report-content, #report-content') || document.body;
              const text = (mainEl.innerText || '').trim();
              const words = text ? text.split(/\\s+/).length : 0;
              const h1s = [...document.querySelectorAll('h1, h2')].map(h => (h.innerText || '').trim());
              const refsFound = new Set();
              const refMatches = text.matchAll(/(?:^|\\n)\\s*\\[(\\d{1,3})\\]\\s+\\S/gm);
              for (const m of refMatches) refsFound.add(parseInt(m[1], 10));
              // Also check li/p with id^="ref-"
              const refEls = document.querySelectorAll('[id^="ref-"]');
              refEls.forEach(el => {
                const m = (el.id || '').match(/^ref-(\\d+)$/);
                if (m) refsFound.add(parseInt(m[1], 10));
              });
              const annexes = ['A', 'B', 'C', 'D'].filter(a => new RegExp('Annexe\\\\s+' + a + '\\\\b', 'i').test(text));
              const chapters = [1,2,3,4,5,6,7,8,9].filter(n => new RegExp('\\\\b' + n + '\\\\.1\\\\s+').test(text));
              const figs = [1,2,3,4,5,6,7,8,9].filter(n => new RegExp('Figure\\\\s+' + n + '\\\\b').test(text));
              return {
                lang,
                content_imgs_count: contentImgs.length,
                content_imgs_broken: contentImgs.filter(i => !i.complete || i.nw <= 0),
                tables,
                words,
                ref_count: refsFound.size,
                ref_el_count: refEls.length,
                annexes,
                chapters,
                figs,
                headings_count: h1s.length,
              };
            })()
            """
        )

        add(
            "html_9_images_loaded",
            dom_stats["content_imgs_count"] >= 9 and len(dom_stats["content_imgs_broken"]) == 0,
            {"count": dom_stats["content_imgs_count"], "broken": dom_stats["content_imgs_broken"]},
        )
        add("html_59_tables_present", dom_stats["tables"] == 59, {"tables": dom_stats["tables"]})

        src_tot_w = src_info["total_non_toc_words"]
        html_word_ratio = round(dom_stats["words"] / src_tot_w, 4) if src_tot_w else 0.0
        add(
            "html_text_parity",
            html_word_ratio >= 0.96 and len(dom_stats["chapters"]) == 9 and dom_stats["ref_count"] >= 288 and dom_stats["annexes"] == ["A", "B", "C", "D"] and len(dom_stats["figs"]) == 9,
            {
                "html_words": dom_stats["words"],
                "src_non_toc_words": src_tot_w,
                "ratio": html_word_ratio,
                "chapters": dom_stats["chapters"],
                "ref_count": dom_stats["ref_count"],
                "annexes": dom_stats["annexes"],
                "figs": dom_stats["figs"],
            },
        )

        # ---- (C) Justification & French Hyphenation ----
        typo_check = cdp.eval_js(
            """
            (() => {
              const lang = document.documentElement.getAttribute('lang') || '';
              const mainEl = document.querySelector('main, article, .report-content, #report-content') || document.body;
              const prosePs = [...mainEl.querySelectorAll('p')].filter(p => {
                if (p.closest('table, figcaption, header, nav, aside, dialog, .references, #references, .ref-list, .equation, .meta, .hero, .report-hero, .cover, .title-block')) return false;
                const txt = (p.innerText || '').trim();
                return txt.split(/\\s+/).length >= 30 && !/^\\[\\d+\\]/.test(txt) && !/^(Figure|Tableau)\\s+\\d+/.test(txt);
              });
              let justified = 0;
              let hyphenated = 0;
              const notJustSamples = [];
              for (const p of prosePs) {
                const cs = getComputedStyle(p);
                const okJ = cs.textAlign === 'justify';
                const okH = cs.hyphens === 'auto' || cs.webkitHyphens === 'auto';
                if (okJ) justified++;
                else if (notJustSamples.length < 5) notJustSamples.push({cls: p.className, ta: cs.textAlign, txt: (p.innerText || '').slice(0, 60)});
                if (okH) hyphenated++;
              }
              const headings = [...mainEl.querySelectorAll('h1, h2, h3')];
              const headingsJustified = headings.filter(h => getComputedStyle(h).textAlign === 'justify').map(h => h.innerText.slice(0, 50));
              const cells = [...mainEl.querySelectorAll('table th, table td')].slice(0, 300);
              const cellsJustified = cells.filter(c => getComputedStyle(c).textAlign === 'justify').map(c => c.innerText.slice(0, 40));
              return {
                lang,
                prose_count: prosePs.length,
                justified,
                hyphenated,
                justified_ratio: prosePs.length ? +(justified / prosePs.length).toFixed(4) : 0,
                hyphenated_ratio: prosePs.length ? +(hyphenated / prosePs.length).toFixed(4) : 0,
                not_justified_samples: notJustSamples,
                headings_count: headings.length,
                headings_justified: headingsJustified.slice(0, 5),
                cells_checked: cells.length,
                cells_justified: cellsJustified.slice(0, 5),
              };
            })()
            """
        )
        add(
            "html_french_justify_and_hyphens",
            typo_check["lang"].lower().startswith("fr")
            and typo_check["prose_count"] >= 100
            and typo_check["justified_ratio"] >= 0.95
            and typo_check["hyphenated_ratio"] >= 0.95
            and len(typo_check["headings_justified"]) == 0
            and len(typo_check["cells_justified"]) == 0,
            typo_check,
        )

        # ---- Screenshot of report HTML at 1440x900 (top / Ch1 view) ----
        cdp.eval_js("window.scrollTo(0, 0); true;")
        cdp.drain_events(0.2)
        rep_top_png = render_dir / "rapport_html_1440x900_top.png"
        cdp.screenshot(rep_top_png)
        screenshots["rapport_html_top"] = str(rep_top_png)

        # Also capture a clean Chapter 1 view showing justified text + sidebar TOC
        cdp.eval_js(
            """
            (() => {
              const sec = document.getElementById('sec-ch1') || document.querySelector('#report-body section');
              if (sec) sec.scrollIntoView({behavior: 'instant', block: 'start'});
              return true;
            })()
            """
        )
        cdp.drain_events(0.25)
        rep_body_png = render_dir / "rapport_html_1440x900_body.png"
        cdp.screenshot(rep_body_png)
        screenshots["rapport_html_body"] = str(rep_body_png)
        if brain_dir is not None:
            brain_rep = brain_dir / "publication_rapport_html_1440x900.png"
            shutil.copy2(rep_body_png, brain_rep)
            screenshots["brain_rapport_html"] = str(brain_rep)

        # ---- (C2) Table Header Citation Link Contrast (WCAG AA >= 4.5) ----
        thead_contrast = cdp.eval_js(
            """
            (() => {
              function parseRGB(s) {
                const m = (s || '').match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)/);
                return m ? [+m[1], +m[2], +m[3]] : [0, 0, 0];
              }
              function lum([r, g, b]) {
                const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
                return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
              }
              function ratio(c1, c2) {
                const l1 = lum(c1), l2 = lum(c2);
                return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
              }
              const links = [...document.querySelectorAll('table thead a, table th a')];
              const bad = [];
              for (const a of links) {
                const th = a.closest('th');
                if (!th) continue;
                const fg = parseRGB(getComputedStyle(a).color);
                const bg = parseRGB(getComputedStyle(th).backgroundColor);
                const cr = +ratio(fg, bg).toFixed(2);
                if (cr < 4.5) {
                  bad.push({text: (a.innerText || '').trim(), fg, bg, contrast: cr});
                }
              }
              return {checked: links.length, low_contrast: bad};
            })()
            """
        )
        add("html_thead_cite_link_contrast", len(thead_contrast["low_contrast"]) == 0, thead_contrast)

        # ---- (D) Interactive: Sidebar TOC click + Scrollspy (wait for smooth scroll settle) ----
        toc_res = cdp.eval_js_async(
            """
            (async () => {
              async function waitScrollSettle(maxMs = 2600) {
                const start = performance.now();
                let lastY = window.scrollY;
                let stable = 0;
                while (performance.now() - start < maxMs) {
                  await new Promise(r => setTimeout(r, 90));
                  const cur = window.scrollY;
                  if (Math.abs(cur - lastY) < 2) {
                    stable++;
                    if (stable >= 3 && performance.now() - start > 250) break;
                  } else {
                    stable = 0;
                    lastY = cur;
                  }
                }
              }
              const sidebar = document.getElementById('toc-sidebar') || document.querySelector('aside.toc-sidebar');
              if (!sidebar) return {ok: false, reason: 'No #toc-sidebar found'};
              const chLinks = [...sidebar.querySelectorAll('a.toc-link--ch')];
              if (chLinks.length < 5) return {ok: false, reason: 'Too few chapter TOC links', count: chLinks.length};
              const header = document.querySelector('header.pub-header, header');
              const headerH = header ? header.getBoundingClientRect().height : 0;

              // Pick 4 chapter links across the whole report + 1 expanded subsection link
              const picks = [chLinks[0], chLinks[Math.floor(chLinks.length * 0.35)], chLinks[Math.floor(chLinks.length * 0.7)], chLinks[chLinks.length - 1]];
              const results = [];
              let activeDetected = 0;
              for (const a of picks) {
                const href = a.getAttribute('href') || '';
                const tid = decodeURIComponent(href.slice(1));
                const target = document.getElementById(tid);
                if (!target) { results.push({href, exists: false}); continue; }
                a.click();
                await waitScrollSettle();
                window.dispatchEvent(new Event('scroll'));
                await new Promise(r => setTimeout(r, 200));
                const rect = target.getBoundingClientRect();
                const activeLink = sidebar.querySelector('a.toc-link.is-active, a.toc-link.active, a.toc-link[aria-current="true"]');
                const activeTarget = activeLink ? activeLink.getAttribute('href') : null;
                if (activeLink) activeDetected++;
                results.push({
                  href,
                  exists: true,
                  scrollY: Math.round(window.scrollY),
                  targetTop: Math.round(rect.top),
                  headerH: Math.round(headerH),
                  visibleBelowHeader: rect.top >= headerH - 25 && rect.top <= window.innerHeight * 0.65,
                  activeTarget,
                });
              }
              // Test expanding a chapter group and clicking a subsection link
              let subOk = false;
              const expBtn = sidebar.querySelector('.toc-expand-btn');
              if (expBtn) {
                const grp = expBtn.closest('.toc-group');
                const subList = grp ? grp.querySelector('.toc-sub') : null;
                if (subList && subList.hidden) expBtn.click();
                await new Promise(r => setTimeout(r, 100));
                const subLink = subList ? subList.querySelector('a.toc-link') : null;
                if (subLink) {
                  const subId = (subLink.getAttribute('href') || '').slice(1);
                  const subTarget = document.getElementById(subId);
                  subLink.click();
                  await waitScrollSettle();
                  const sr = subTarget ? subTarget.getBoundingClientRect() : null;
                  subOk = !!(sr && sr.top >= headerH - 25 && sr.top <= window.innerHeight * 0.65);
                  results.push({href: '#' + subId, exists: !!subTarget, targetTop: sr ? Math.round(sr.top) : null, visibleBelowHeader: subOk, kind: 'subsection'});
                }
              }
              return {
                ok: results.length >= 4 && results.every(r => r.exists && r.visibleBelowHeader) && activeDetected >= 2 && subOk,
                chapter_links: chLinks.length,
                activeDetected,
                subOk,
                results,
              };
            })()
            """
        )
        add("html_interactive_toc_and_scrollspy", bool(toc_res and toc_res.get("ok")), toc_res)

        # ---- (E) Interactive: Keyword Search ----
        search_res = cdp.eval_js_async(
            """
            (async () => {
              const inp = document.querySelector('input[type="search"], input[id*="search" i], input[class*="search" i], input[placeholder*="Recherch" i]');
              if (!inp) return {ok: false, reason: 'No search input found'};
              inp.focus();
              inp.value = 'BSIF';
              inp.dispatchEvent(new Event('input', {bubbles: true}));
              inp.dispatchEvent(new Event('change', {bubbles: true}));
              inp.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', bubbles: true}));
              await new Promise(r => setTimeout(r, 350));
              const marks = document.querySelectorAll('mark, .search-hit, .search-highlight, .highlight').length;
              // Check status / counter text near search
              const container = inp.closest('form, div, aside, section, header') || document.body;
              const statusText = (container.innerText || '').trim().slice(0, 120);
              const nextBtn = document.querySelector('[id*="search-next" i], [class*="search-next" i], button[aria-label*="suivant" i], button[title*="suivant" i]');
              let navClicked = false;
              const scrollBefore = window.scrollY;
              if (nextBtn) {
                nextBtn.click();
                await new Promise(r => setTimeout(r, 250));
                navClicked = true;
              }
              const scrollAfter = window.scrollY;
              // Clear search
              inp.value = '';
              inp.dispatchEvent(new Event('input', {bubbles: true}));
              await new Promise(r => setTimeout(r, 250));
              const marksAfterClear = document.querySelectorAll('mark, .search-hit, .search-highlight, .highlight').length;
              return {
                ok: marks > 0 && marksAfterClear === 0,
                marks,
                marksAfterClear,
                navClicked,
                scrollBefore: Math.round(scrollBefore),
                scrollAfter: Math.round(scrollAfter),
                statusText,
              };
            })()
            """
        )
        add("html_interactive_keyword_search", bool(search_res and search_res.get("ok")), search_res)

        # ---- (F) Interactive: Lightbox <dialog> on a Figure ----
        lightbox_res = cdp.eval_js_async(
            """
            (async () => {
              const figImg = document.querySelector('figure img, .figure img, main img');
              if (!figImg) return {ok: false, reason: 'No figure image found'};
              figImg.scrollIntoView({behavior: 'instant', block: 'center'});
              await new Promise(r => setTimeout(r, 150));
              // Click image or its button/figure wrapper
              const clickTarget = figImg.closest('button') || figImg;
              clickTarget.click();
              await new Promise(r => setTimeout(r, 250));
              const dlg = document.querySelector('dialog[open]');
              if (!dlg) return {ok: false, reason: 'No <dialog open> after clicking figure image'};
              const dlgImg = dlg.querySelector('img');
              const openedInfo = {
                open: dlg.open,
                imgSrc: dlgImg ? dlgImg.getAttribute('src') : null,
                imgLoaded: dlgImg ? (dlgImg.complete && dlgImg.naturalWidth > 0) : false,
              };
              // Close via dedicated close button (never matching prev/next buttons)
              const closeBtn = dlg.querySelector('form[method="dialog"] button[type="submit"]')
                || dlg.querySelector('.lb-btn--close')
                || dlg.querySelector('button[aria-label*="ferm" i]')
                || dlg.querySelector('button[class*="close" i]');
              if (closeBtn) {
                closeBtn.click();
              } else {
                dlg.close();
              }
              await new Promise(r => setTimeout(r, 200));
              return {
                ok: openedInfo.open && openedInfo.imgLoaded && !dlg.open,
                openedInfo,
                closeBtnUsed: closeBtn ? closeBtn.className : 'dialog.close()',
                closedAfter: !dlg.open,
              };
            })()
            """
        )
        add("html_interactive_figure_lightbox", bool(lightbox_res and lightbox_res.get("ok")), lightbox_res)

        # ---- (G) Interactive: Citation [1] Jump to References (+ backlink return) ----
        cit_res = cdp.eval_js_async(
            """
            (async () => {
              async function waitScrollSettle(maxMs = 3000) {
                const start = performance.now();
                let lastY = window.scrollY;
                let stable = 0;
                while (performance.now() - start < maxMs) {
                  await new Promise(r => setTimeout(r, 90));
                  const cur = window.scrollY;
                  if (Math.abs(cur - lastY) < 2) {
                    stable++;
                    if (stable >= 3 && performance.now() - start > 250) break;
                  } else {
                    stable = 0;
                    lastY = cur;
                  }
                }
              }
              window.scrollTo({top: 0, behavior: 'instant'});
              await new Promise(r => setTimeout(r, 150));
              const link = document.querySelector('a.cite-link[href="#ref-1"]')
                || [...document.querySelectorAll('a[href="#ref-1"]')].find(a => !a.closest('.references, #sec-references'));
              if (!link) return {ok: false, reason: 'No citation [1] link found'};
              const href = link.getAttribute('href') || '';
              const target = document.getElementById(href.slice(1));
              if (!target) return {ok: false, reason: 'Target not found for ' + href};
              link.click();
              await waitScrollSettle();
              const rect = target.getBoundingClientRect();
              const arrivedAtRef = window.scrollY > 5000 && rect.top >= -20 && rect.top <= window.innerHeight;
              // Test return backlink if present
              const backLink = target.querySelector('a.ref-backlink');
              let backReturned = true;
              let scrollAfterBack = null;
              if (backLink) {
                backLink.click();
                await waitScrollSettle();
                scrollAfterBack = Math.round(window.scrollY);
                backReturned = scrollAfterBack < window.scrollY + 100 && scrollAfterBack < 25000;
              }
              return {
                ok: arrivedAtRef && backReturned,
                href,
                scrollAtRef: Math.round(rect.top),
                arrivedAtRef,
                backReturned,
                scrollAfterBack,
                targetText: (target.innerText || '').trim().slice(0, 90),
              };
            })()
            """
        )
        add("html_interactive_citation_jump", bool(cit_res and cit_res.get("ok")), cit_res)

        # ---- (H) @media print Emulation ----
        cdp.send("Emulation.setEmulatedMedia", {"media": "print"})
        cdp.drain_events(0.2)
        print_res = cdp.eval_js(
            """
            (() => {
              const header = document.querySelector('header.pub-header, header');
              const aside = document.querySelector('#toc-sidebar, aside.toc-sidebar');
              const backTop = document.getElementById('btn-top');
              return {
                headerHidden: !header || getComputedStyle(header).display === 'none',
                asideHidden: !aside || getComputedStyle(aside).display === 'none',
                backTopHidden: !backTop || getComputedStyle(backTop).display === 'none',
                headerDisplay: header ? getComputedStyle(header).display : 'none',
                asideDisplay: aside ? getComputedStyle(aside).display : 'none',
                backTopDisplay: backTop ? getComputedStyle(backTop).display : 'none',
              };
            })()
            """
        )
        cdp.send("Emulation.setEmulatedMedia", {"media": "screen"})
        cdp.drain_events(0.15)
        add("html_media_print", bool(print_res and print_res["headerHidden"] and print_res["asideHidden"] and print_res["backTopHidden"]), print_res)

        # ---- (I) Responsive Viewports (1440x900, 1280x800, 800x900) ----
        vp_results: list[dict[str, Any]] = []
        for vw, vh in ((1440, 900), (1280, 800), (800, 900)):
            cdp.set_viewport(vw, vh)
            cdp.eval_js("window.scrollTo(0, 0); true;")
            cdp.drain_events(0.2)
            vp = cdp.eval_js(
                """
                (() => {
                  const sw = document.documentElement.scrollWidth;
                  const iw = window.innerWidth;
                  // Find any offending element wider than viewport if overflow exists
                  let offenders = [];
                  if (sw > iw + 2) {
                    for (const el of document.querySelectorAll('*')) {
                      const r = el.getBoundingClientRect();
                      if (r.right > iw + 2 && r.width > 0 && getComputedStyle(el).position !== 'fixed') {
                        offenders.push({tag: el.tagName, cls: String(el.className || '').slice(0, 40), right: Math.round(r.right), w: Math.round(r.width)});
                        if (offenders.length >= 5) break;
                      }
                    }
                  }
                  return {innerWidth: iw, scrollWidth: sw, overflowPx: Math.max(0, sw - iw), ok: sw <= iw + 2, offenders};
                })()
                """
            )
            vp["viewport"] = f"{vw}x{vh}"
            vp_results.append(vp)
            if vw == 800:
                p800 = render_dir / "rapport_html_800x900.png"
                cdp.screenshot(p800)
                screenshots["rapport_html_800x900"] = str(p800)

        add("html_responsive_zero_horizontal_overflow", all(v["ok"] for v in vp_results), vp_results)

        # ---- (J) Check console errors after all interactions ----
        post_http_errors = {
            "console": list(cdp.console_errors),
            "exceptions": list(cdp.js_exceptions),
            "log": list(cdp.log_errors),
        }
        add("html_http_zero_errors_after_interactions", len(post_http_errors["console"]) == 0 and len(post_http_errors["exceptions"]) == 0 and len(post_http_errors["log"]) == 0, post_http_errors)

        # ---- (K) Load over file:/// ----
        cdp.set_viewport(1440, 900)
        cdp.clear_errors()
        cdp.navigate(file_url)
        file_stats = cdp.eval_js(
            """
            (() => {
              const imgs = [...document.querySelectorAll('img')].filter(i => !i.closest('dialog'));
              const broken = imgs.filter(i => !i.complete || i.naturalWidth <= 0).map(i => i.getAttribute('src'));
              return {
                img_count: imgs.length,
                broken,
                tables: document.querySelectorAll('table').length,
                overflowPx: Math.max(0, document.documentElement.scrollWidth - window.innerWidth),
              };
            })()
            """
        )
        file_errors = {
            "console": list(cdp.console_errors),
            "exceptions": list(cdp.js_exceptions),
            "log": list(cdp.log_errors),
        }
        add(
            "html_file_protocol_clean",
            len(file_errors["console"]) == 0
            and len(file_errors["exceptions"]) == 0
            and len(file_errors["log"]) == 0
            and file_stats["img_count"] >= 9
            and len(file_stats["broken"]) == 0
            and file_stats["tables"] == 59
            and file_stats["overflowPx"] <= 2,
            {"errors": file_errors, "stats": file_stats},
        )

    return {
        "passed": all(c["passed"] for c in checks),
        "checks": checks,
        "screenshots": screenshots,
    }


# ---------------------------------------------------------------------------
# 3. Verify Unified Portal (`publication/index.html`) & Autonomy of `publication/`
# ---------------------------------------------------------------------------

class LinkExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for k, v in attrs:
            if k in ("href", "src") and v:
                self.refs.append((tag, v.strip()))


def _check_html_links_confined(html_file: Path, pub_dir: Path, base_http_url: str) -> dict[str, Any]:
    parser = LinkExtractor()
    parser.feed(html_file.read_text(encoding="utf-8", errors="replace"))
    pub_resolved = pub_dir.resolve()
    broken_fs: list[dict[str, str]] = []
    escaped_root: list[dict[str, str]] = []
    broken_http: list[dict[str, Any]] = []
    broken_anchors: list[dict[str, str]] = []
    checked_local: list[str] = []
    id_cache: dict[Path, set[str]] = {}

    seen_urls: set[str] = set()
    for tag, raw in parser.refs:
        if raw.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
            continue
        if raw.startswith(("http://", "https://")):
            # External font CDN / references are allowed, skip local resolution
            continue
        if raw.startswith("file:") or re.match(r"^[A-Za-z]:[\\/]", raw) or raw.startswith("/"):
            escaped_root.append({"tag": tag, "url": raw, "reason": "absolute_path"})
            continue

        # Split fragment and query
        frag = raw.split("#", 1)[1] if "#" in raw else ""
        clean_rel = raw.split("#", 1)[0].split("?", 1)[0]
        if not clean_rel:
            continue
        clean_rel_unquoted = urllib.parse.unquote(clean_rel)
        target = (html_file.parent / clean_rel_unquoted).resolve()
        try:
            rel_to_pub = target.relative_to(pub_resolved).as_posix()
        except ValueError:
            escaped_root.append({"tag": tag, "url": raw, "resolved": str(target)})
            continue

        checked_local.append(rel_to_pub)
        if not target.is_file():
            broken_fs.append({"tag": tag, "url": raw, "resolved": str(target)})
            continue

        # Verify cross-file #fragment anchor exists in target HTML
        if frag and target.suffix.lower() in (".html", ".htm"):
            if target not in id_cache:
                id_cache[target] = set(re.findall(r'id="([^"]+)"', target.read_text(encoding="utf-8", errors="replace")))
            if frag not in id_cache[target]:
                broken_anchors.append({"tag": tag, "url": raw, "missing_id": frag})

        if rel_to_pub not in seen_urls:
            seen_urls.add(rel_to_pub)
            http_target = f"{base_http_url}/{urllib.parse.quote(rel_to_pub)}"
            try:
                req = urllib.request.Request(http_target, method="HEAD")
                with urllib.request.urlopen(req, timeout=5.0) as resp:
                    if resp.status != 200:
                        broken_http.append({"url": rel_to_pub, "status": resp.status})
            except Exception as e:
                broken_http.append({"url": rel_to_pub, "error": str(e)})

    return {
        "file": html_file.relative_to(pub_resolved).as_posix(),
        "local_refs_checked": len(checked_local),
        "broken_fs": broken_fs,
        "escaped_root": escaped_root,
        "broken_http": broken_http,
        "broken_anchors": broken_anchors,
        "ok": len(broken_fs) == 0 and len(escaped_root) == 0 and len(broken_http) == 0 and len(broken_anchors) == 0,
    }


def verify_portal_and_autonomy(
    pub_dir: Path,
    base_http_url: str,
    render_dir: Path,
    brain_dir: Path | None,
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    screenshots: dict[str, str] = {}

    def add(name: str, passed: bool, detail: Any) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    required_rel_files = [
        "index.html",
        "magazine/magazine.html",
        "magazine/magazine.pdf",
        "rapport/rapport.html",
        "rapport/rapport.pdf",
        f"rapport/{DOCX_FILENAME}",
    ]
    req_results: list[dict[str, Any]] = []
    for rel in required_rel_files:
        fp = pub_dir / rel
        exists = fp.is_file()
        size = fp.stat().st_size if exists else 0
        status = None
        if exists:
            try:
                req = urllib.request.Request(f"{base_http_url}/{urllib.parse.quote(rel)}", method="HEAD")
                with urllib.request.urlopen(req, timeout=5.0) as resp:
                    status = resp.status
            except Exception as e:
                status = str(e)
        req_results.append({"rel": rel, "exists": exists, "size": size, "http_status": status})

    add(
        "portal_required_deliverables_200_ok",
        all(r["exists"] and r["size"] > 1000 and r["http_status"] == 200 for r in req_results),
        req_results,
    )

    # Verify all relative links inside index.html, rapport/rapport.html, magazine/magazine.html
    link_audits: list[dict[str, Any]] = []
    for rel_html in ("index.html", "rapport/rapport.html", "magazine/magazine.html"):
        hp = pub_dir / rel_html
        if hp.is_file():
            link_audits.append(_check_html_links_confined(hp, pub_dir, base_http_url))
    add("publication_autonomy_all_links_confined_200", len(link_audits) == 3 and all(a["ok"] for a in link_audits), link_audits)

    # Check publication/magazine/magazine.pdf has 29 pages
    mag_pdf = pub_dir / "magazine" / "magazine.pdf"
    if mag_pdf.is_file():
        mdoc = pymupdf.open(str(mag_pdf))
        mpages = len(mdoc)
        mdoc.close()
        add("publication_magazine_pdf_29_pages", mpages == 29, {"pages": mpages})
    else:
        add("publication_magazine_pdf_29_pages", False, {"error": "missing"})

    # Real Chrome CDP check on publication/index.html (HTTP + file:///)
    index_path = pub_dir / "index.html"
    if index_path.is_file():
        with ChromeCDP(width=1440, height=900) as cdp:
            # HTTP
            cdp.clear_errors()
            cdp.navigate(f"{base_http_url}/index.html")
            idx_http_errs = {"console": list(cdp.console_errors), "exceptions": list(cdp.js_exceptions), "log": list(cdp.log_errors)}
            idx_dom = cdp.eval_js(
                """
                (() => {
                  const imgs = [...document.querySelectorAll('img')];
                  const broken = imgs.filter(i => !i.complete || i.naturalWidth <= 0).map(i => i.getAttribute('src'));
                  const hrefs = [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href') || '');
                  const expected = [
                    'magazine/magazine.html',
                    'magazine/magazine.pdf',
                    'rapport/rapport.html',
                    'rapport/rapport.pdf',
                    'rapport/Interoperabilite_Automatisation_Agentique_Services_Financiers_2027_2031.docx',
                  ];
                  const missingTargets = expected.filter(t => !hrefs.some(h => h.split('?')[0].split('#')[0] === t));
                  return {
                    img_count: imgs.length,
                    broken,
                    link_count: hrefs.length,
                    missingTargets,
                    hrefs,
                  };
                })()
                """
            )
            add(
                "portal_http_clean_and_all_links_present",
                len(idx_http_errs["console"]) == 0
                and len(idx_http_errs["exceptions"]) == 0
                and len(idx_http_errs["log"]) == 0
                and len(idx_dom["broken"]) == 0
                and len(idx_dom["missingTargets"]) == 0,
                {"errors": idx_http_errs, "dom": idx_dom},
            )

            # Screenshot at 1440x900
            idx_png = render_dir / "portal_index_1440x900.png"
            cdp.screenshot(idx_png)
            screenshots["portal_index"] = str(idx_png)
            if brain_dir is not None:
                brain_idx = brain_dir / "publication_index_1440x900.png"
                shutil.copy2(idx_png, brain_idx)
                screenshots["brain_portal_index"] = str(brain_idx)

            # Responsive viewports for index.html
            vp_res = []
            for vw, vh in ((1440, 900), (1280, 800), (800, 900)):
                cdp.set_viewport(vw, vh)
                ov = cdp.eval_js("({innerWidth: window.innerWidth, scrollWidth: document.documentElement.scrollWidth, ok: document.documentElement.scrollWidth <= window.innerWidth + 2})")
                ov["viewport"] = f"{vw}x{vh}"
                vp_res.append(ov)
            add("portal_responsive_zero_overflow", all(v["ok"] for v in vp_res), vp_res)

            # file:/// on index.html
            cdp.set_viewport(1440, 900)
            cdp.clear_errors()
            cdp.navigate(index_path.resolve().as_uri())
            f_errs = {"console": list(cdp.console_errors), "exceptions": list(cdp.js_exceptions), "log": list(cdp.log_errors)}
            f_broken = cdp.eval_js("[...document.querySelectorAll('img')].filter(i => !i.complete || i.naturalWidth <= 0).map(i => i.getAttribute('src'))")
            add(
                "portal_file_protocol_clean",
                len(f_errs["console"]) == 0 and len(f_errs["exceptions"]) == 0 and len(f_errs["log"]) == 0 and len(f_broken) == 0,
                {"errors": f_errs, "broken_imgs": f_broken},
            )

            # Quick CDP sanity check on publication/magazine/magazine.html (HTTP & v4-noel #btn-snow)
            mag_html = pub_dir / "magazine" / "magazine.html"
            if mag_html.is_file():
                cdp.clear_errors()
                cdp.navigate(f"{base_http_url}/magazine/magazine.html")
                m_errs = {"console": list(cdp.console_errors), "exceptions": list(cdp.js_exceptions), "log": list(cdp.log_errors)}
                m_stats = cdp.eval_js(
                    """
                    (() => {
                      const imgs = [...document.querySelectorAll('img')];
                      const broken = imgs.filter(i => !i.complete || i.naturalWidth <= 0).map(i => i.getAttribute('src'));
                      const snowBtn = document.getElementById('btn-snow');
                      let snowToggleOk = true;
                      if (snowBtn) {
                        const before = snowBtn.getAttribute('aria-pressed');
                        snowBtn.click();
                        const mid = snowBtn.getAttribute('aria-pressed');
                        snowBtn.click();
                        const after = snowBtn.getAttribute('aria-pressed');
                        snowToggleOk = (before !== mid) && (before === after);
                      }
                      return {
                        pages: document.querySelectorAll('.mag-page').length,
                        imgs: imgs.length,
                        broken,
                        hasSnowBtn: !!snowBtn,
                        snowToggleOk,
                        coverText: (document.querySelector('#page-01')?.innerText || '').slice(0, 180),
                      };
                    })()
                    """
                )
                # Verify snow layer hidden in @media print if present
                cdp.send("Emulation.setEmulatedMedia", {"media": "print"})
                cdp.drain_events(0.15)
                snow_print_hidden = cdp.eval_js(
                    """
                    (() => {
                      const layer = document.querySelector('.snow-layer, #snow-layer, .holiday-snow');
                      return !layer || getComputedStyle(layer).display === 'none';
                    })()
                    """
                )
                cdp.send("Emulation.setEmulatedMedia", {"media": "screen"})
                cdp.drain_events(0.1)
                m_stats["snowPrintHidden"] = snow_print_hidden
                add(
                    "publication_magazine_html_clean",
                    len(m_errs["console"]) == 0
                    and len(m_errs["exceptions"]) == 0
                    and len(m_errs["log"]) == 0
                    and m_stats["pages"] == 29
                    and len(m_stats["broken"]) == 0
                    and m_stats["snowToggleOk"]
                    and snow_print_hidden,
                    {"errors": m_errs, "stats": m_stats},
                )

    return {
        "passed": all(c["passed"] for c in checks),
        "checks": checks,
        "screenshots": screenshots,
    }


# ---------------------------------------------------------------------------
# Report Generation (JSON + Markdown)
# ---------------------------------------------------------------------------

def write_reports(pub_dir: Path, report: dict[str, Any]) -> None:
    json_path = pub_dir / "QA_REPORT.json"
    md_path = pub_dir / "QA_REPORT.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    all_checks = []
    for sec_key, sec_title in (
        ("docx", "1. Rapport Word révisé (OOXML)"),
        ("pdf", "2. Rapport PDF de publication (PyMuPDF)"),
        ("report_html", "3. Rapport HTML interactif (Chrome CDP HTTP + file:///)"),
        ("portal_and_autonomy", "4. Portail unifié & autonomie de `publication/`"),
    ):
        sec = report["sections"].get(sec_key, {})
        for c in sec.get("checks", []):
            all_checks.append((sec_title, c))

    passed_n = sum(1 for _, c in all_checks if c["passed"])
    total_n = len(all_checks)
    overall = "PASS (100 %)" if report["overall_passed"] else f"FAIL ({passed_n}/{total_n} PASS)"

    lines = [
        "# Rapport QA — Pack de publication complet (`publication/`)",
        "",
        f"- **Date** : {report['timestamp']}",
        f"- **Verdict global** : **{overall}** (`{passed_n}/{total_n}` contrôles réussis)",
        f"- **Source de référence** : `{report['source_docx']}`",
        "",
        "## Synthèse par volet",
        "",
        "| Volet | Statut | Contrôles réussis |",
        "| :--- | :---: | :---: |",
    ]
    for sec_key, sec_title in (
        ("docx", "1. Rapport Word révisé (OOXML)"),
        ("pdf", "2. Rapport PDF (PyMuPDF)"),
        ("report_html", "3. Rapport HTML interactif (Chrome CDP)"),
        ("portal_and_autonomy", "4. Portail unifié & autonomie"),
    ):
        sec = report["sections"].get(sec_key, {})
        cs = sec.get("checks", [])
        ok_n = sum(1 for c in cs if c["passed"])
        st = "PASS" if sec.get("passed") else "FAIL"
        lines.append(f"| {sec_title} | **{st}** | {ok_n} / {len(cs)} |")

    lines.append("")
    for sec_key, sec_title in (
        ("docx", "1. Rapport Word révisé (OOXML)"),
        ("pdf", "2. Rapport PDF (PyMuPDF)"),
        ("report_html", "3. Rapport HTML interactif (Chrome CDP HTTP + `file:///`)"),
        ("portal_and_autonomy", "4. Portail unifié (`index.html`) & autonomie de `publication/`"),
    ):
        sec = report["sections"].get(sec_key, {})
        lines.append(f"## {sec_title}")
        lines.append("")
        lines.append("| Contrôle | Résultat | Détails clés |")
        lines.append("| :--- | :---: | :--- |")
        for c in sec.get("checks", []):
            st = "PASS" if c["passed"] else "**FAIL**"
            det_s = json.dumps(c["detail"], ensure_ascii=False)
            if len(det_s) > 180:
                det_s = det_s[:177] + "..."
            det_s = det_s.replace("|", "\\|")
            lines.append(f"| `{c['name']}` | {st} | `{det_s}` |")
        lines.append("")

    if report.get("visual_artifacts"):
        lines.append("## Captures et planches inspectées")
        lines.append("")
        for k, v in report["visual_artifacts"].items():
            lines.append(f"- **{k}** : `{v}`")
        lines.append("")

    md_path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main CLI
# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description="Independent QA suite for publication/")
    ap.add_argument("--pub-dir", default="publication", help="Path to publication/ directory")
    ap.add_argument("--source", default=DOCX_FILENAME, help="Path to root reference DOCX")
    ap.add_argument("--render-dir", default="", help="Directory for QA PNG renders (outside publication/)")
    ap.add_argument("--brain-dir", default="", help="Optional brain dir to save 2 representative screenshots")
    args = ap.parse_args()

    pub_dir = Path(args.pub_dir).resolve()
    src_docx = Path(args.source).resolve()
    if not src_docx.is_file():
        print(f"[error] Reference DOCX not found: {src_docx}", file=sys.stderr)
        return 2

    render_dir = Path(args.render_dir).resolve() if args.render_dir else Path(tempfile.mkdtemp(prefix="pub_qa_renders_"))
    brain_dir = Path(args.brain_dir).resolve() if args.brain_dir else None
    if brain_dir:
        brain_dir.mkdir(parents=True, exist_ok=True)

    print(f"[qa] Parsing reference source DOCX: {src_docx.name} ...")
    src_info = parse_docx(src_docx)
    print(
        f"[qa] Source baseline: body_non_toc={src_info['body_non_toc_words']} words, "
        f"tables={src_info['table_words']} words ({src_info['table_count']} tables), "
        f"figs={src_info['blip_count']}, refs={len(src_info['ref_numbers'])}, "
        f"chapters={len(src_info['chapters_found'])}, annexes={src_info['annexes_found']}"
    )

    rev_docx = pub_dir / "rapport" / DOCX_FILENAME
    pdf_path = pub_dir / "rapport" / "rapport.pdf"

    print("[qa] (1/4) Verifying revised DOCX ...")
    docx_res = verify_docx(src_info, rev_docx)

    print("[qa] (2/4) Verifying rapport.pdf via PyMuPDF ...")
    pdf_res = verify_pdf(src_info, pdf_path, render_dir)

    with LocalStaticServer(pub_dir) as srv:
        base_http = f"http://127.0.0.1:{srv.port}"
        print(f"[qa] (3/4) Verifying rapport.html in real Chrome CDP ({base_http} + file:///) ...")
        html_res = verify_report_html(src_info, pub_dir, base_http, render_dir, brain_dir)

        print(f"[qa] (4/4) Verifying portal index.html & autonomy ({base_http} + file:///) ...")
        portal_res = verify_portal_and_autonomy(pub_dir, base_http, render_dir, brain_dir)

    visual_artifacts: dict[str, str] = {}
    visual_artifacts.update(pdf_res.get("rendered_pages", {}))
    visual_artifacts.update(html_res.get("screenshots", {}))
    visual_artifacts.update(portal_res.get("screenshots", {}))

    overall_passed = bool(
        docx_res["passed"] and pdf_res["passed"] and html_res["passed"] and portal_res["passed"]
    )
    report = {
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "source_docx": str(src_docx),
        "publication_dir": str(pub_dir),
        "overall_passed": overall_passed,
        "sections": {
            "docx": docx_res,
            "pdf": pdf_res,
            "report_html": html_res,
            "portal_and_autonomy": portal_res,
        },
        "visual_artifacts": visual_artifacts,
    }
    write_reports(pub_dir, report)

    for sec_name, sec in report["sections"].items():
        cs = sec["checks"]
        ok_n = sum(1 for c in cs if c["passed"])
        print(f"[qa] {sec_name:20s}: {'PASS' if sec['passed'] else 'FAIL'} ({ok_n}/{len(cs)})")
        for c in cs:
            if not c["passed"]:
                print(f"     FAIL -> {c['name']}: {json.dumps(c['detail'], ensure_ascii=False)[:240]}")

    print(f"[qa] Overall: {'100% PASS' if overall_passed else 'FAIL'}")
    print(f"[qa] Reports written to: {pub_dir / 'QA_REPORT.md'} & QA_REPORT.json")
    return 0 if overall_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
