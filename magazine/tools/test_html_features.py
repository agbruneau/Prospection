#!/usr/bin/env python3
"""
HORIZON AGENTIQUE — Automated End-to-End Browser QA Suite (Chrome CDP)
Tests every interactive HTML feature of magazine/v3/magazine.html in a real Chrome
instance via Chrome DevTools Protocol (stdlib-only WebSocket client, no external deps).

Usage:
    python magazine/tools/test_html_features.py magazine/v3
"""

from __future__ import annotations

import argparse
import base64
import functools
import hashlib
import http.server
import json
import os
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
from pathlib import Path
from typing import Any

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


# ---------------------------------------------------------------------------
# Local Static HTTP Server
# ---------------------------------------------------------------------------

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        pass


class QuietThreadingHTTPServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True

    def handle_error(self, request: Any, client_address: Any) -> None:
        # Ignore benign client-side socket resets from Chrome preconnect/favicon close
        exc_type, _, _ = sys.exc_info()
        if exc_type in (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            return
        super().handle_error(request, client_address)


class LocalStaticServer:
    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir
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
        payload = text.encode("utf-8")
        self._send_frame(0x1, payload)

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

                if opcode == 0x8:  # Close
                    raise ConnectionError("WebSocket closed by server")
                if opcode == 0x9:  # Ping -> Pong
                    self._send_frame(0xA, payload)
                    continue
                if opcode == 0xA:  # Pong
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
    td = tempfile.TemporaryDirectory(prefix="mag_qa_cdp_")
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
        self.proc = subprocess.Popen(
            cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )

        ws_url = self._wait_for_target_ws()
        self.ws = SimpleWS(ws_url, timeout=30.0)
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
            self.js_exceptions.append(
                {
                    "text": det.get("text", ""),
                    "description": exc.get("description", ""),
                    "line": det.get("lineNumber"),
                    "col": det.get("columnNumber"),
                }
            )
        elif method == "Log.entryAdded":
            entry = params.get("entry", {})
            if entry.get("level") == "error":
                self.log_errors.append(
                    {
                        "source": entry.get("source"),
                        "text": entry.get("text"),
                        "url": entry.get("url"),
                    }
                )

    def send(self, method: str, params: dict[str, Any] | None = None, timeout: float = 30.0) -> dict[str, Any]:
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

    def drain_events(self, duration: float = 0.15) -> None:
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
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": dpr,
                "mobile": False,
            },
        )
        # Dispatch resize event & settle layout
        self.eval_js("window.dispatchEvent(new Event('resize')); true;")
        self.drain_events(0.15)

    def navigate(self, url: str, wait_ready: bool = True) -> None:
        self.events.clear()
        self.send("Page.navigate", {"url": url})
        # Wait for Page.loadEventFired
        deadline = time.time() + 20.0
        loaded = False
        while time.time() < deadline:
            if any(e.get("method") == "Page.loadEventFired" for e in self.events):
                loaded = True
                break
            self.drain_events(0.1)
        if not loaded:
            # Fallback check document.readyState
            for _ in range(40):
                if self.eval_js("document.readyState") == "complete":
                    break
                time.sleep(0.1)
        if wait_ready:
            # Wait for fonts + images
            self.eval_js_async(
                """
                (async () => {
                  try { await document.fonts.ready; } catch (e) {}
                  const imgs = [...document.querySelectorAll('img')];
                  await Promise.all(imgs.map(i => i.complete ? Promise.resolve() : new Promise(r => { i.onload = r; i.onerror = r; })));
                  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
                  return true;
                })()
                """
            )
            self.drain_events(0.2)

    def eval_js(self, expr: str) -> Any:
        res = self.send(
            "Runtime.evaluate",
            {"expression": expr, "returnByValue": True, "awaitPromise": False},
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS eval error: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def eval_js_async(self, expr: str, timeout: float = 20.0) -> Any:
        res = self.send(
            "Runtime.evaluate",
            {"expression": expr, "returnByValue": True, "awaitPromise": True},
            timeout=timeout,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS async eval error: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def press_key(self, key: str, code: str, key_code: int) -> None:
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyDown",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": key_code,
                "nativeVirtualKeyCode": key_code,
            },
        )
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": key_code,
                "nativeVirtualKeyCode": key_code,
            },
        )

    def wait_scroll_settled(self, max_wait: float = 2.5, stable_for: float = 0.28) -> float:
        """Wait until window.scrollY stops moving (handles smooth scrolling & IO updates)."""
        deadline = time.time() + max_wait
        last_y = self.eval_js("window.scrollY")
        stable_since = time.time()
        while time.time() < deadline:
            time.sleep(0.06)
            cur_y = self.eval_js("window.scrollY")
            if abs((cur_y or 0) - (last_y or 0)) > 0.5:
                last_y = cur_y
                stable_since = time.time()
            elif time.time() - stable_since >= stable_for:
                break
        # Wait 2 rAFs for IntersectionObserver callback
        self.eval_js_async(
            "new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 60))))"
        )
        self.drain_events(0.08)
        return float(self.eval_js("window.scrollY") or 0.0)

    def screenshot(self, out_path: Path) -> Path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        res = self.send("Page.captureScreenshot", {"format": "png", "fromSurface": True})
        raw = base64.b64decode(res["data"])
        out_path.write_bytes(raw)
        return out_path


# ---------------------------------------------------------------------------
# Test Matrix Implementation
# ---------------------------------------------------------------------------

def make_result(name: str, passed: bool, details: dict[str, Any], failures: list[str] | None = None) -> dict[str, Any]:
    return {
        "name": name,
        "status": "PASS" if passed else "FAIL",
        "passed": passed,
        "failures": failures or [],
        "details": details,
    }


def test_1_health_and_assets(cdp: ChromeCDP, url: str, mode_label: str) -> dict[str, Any]:
    cdp.clear_errors()
    cdp.set_viewport(1440, 900)
    cdp.navigate(url)
    cdp.drain_events(0.35)

    info = cdp.eval_js(
        """
        (() => {
          const pages = [...document.querySelectorAll('.mag-page')];
          const imgs = [...document.querySelectorAll('img')];
          const broken = imgs
            .filter(i => !i.complete || i.naturalWidth === 0)
            .map(i => ({ src: i.getAttribute('src'), complete: i.complete, w: i.naturalWidth, h: i.naturalHeight }));
          const uniqueAssets = [...new Set(imgs.map(i => i.getAttribute('src')))];
          const loadedFonts = [...document.fonts]
            .filter(f => f.status === 'loaded')
            .map(f => `${f.family}:${f.weight}:${f.style}`);
          const loadedFamilies = [...new Set([...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/^"|"$/g, '')))];
          return {
            page_count: pages.length,
            img_count: imgs.length,
            unique_assets_count: uniqueAssets.length,
            unique_assets: uniqueAssets,
            broken_images: broken,
            loaded_fonts_count: loadedFonts.length,
            loaded_families: loadedFamilies,
            html_lang: document.documentElement.lang || '',
            title: document.title
          };
        })()
        """
    )

    failures: list[str] = []
    if cdp.console_errors:
        failures.append(f"console.error detected ({len(cdp.console_errors)}): {cdp.console_errors[:3]}")
    if cdp.js_exceptions:
        failures.append(f"JS exceptions detected ({len(cdp.js_exceptions)}): {cdp.js_exceptions[:3]}")
    if info["page_count"] != 29:
        failures.append(f"Expected 29 .mag-page, found {info['page_count']}")
    if info["broken_images"]:
        failures.append(f"Broken images ({len(info['broken_images'])}): {info['broken_images']}")
    if info["unique_assets_count"] < 14:
        failures.append(f"Expected >= 14 unique PNG/SVG assets, found {info['unique_assets_count']}")
    if info["loaded_fonts_count"] == 0:
        failures.append("No web fonts loaded (document.fonts loaded count == 0)")

    details = {
        "protocol": mode_label,
        "url": url,
        **info,
        "console_errors": list(cdp.console_errors),
        "js_exceptions": list(cdp.js_exceptions),
        "log_errors": list(cdp.log_errors),
    }
    return make_result(f"1. Santé console, DOM & actifs ({mode_label})", len(failures) == 0, details, failures)


def test_2_navigation_and_toc(cdp: ChromeCDP, base_url: str) -> dict[str, Any]:
    cdp.clear_errors()
    cdp.set_viewport(1440, 900)
    cdp.navigate(base_url)

    pills = cdp.eval_js(
        """
        [...document.querySelectorAll('.screen-nav .nav-pill')].map((a, i) => ({
          index: i,
          text: a.textContent.trim(),
          href: a.getAttribute('href') || ''
        }))
        """
    )

    failures: list[str] = []
    pill_results: list[dict[str, Any]] = []

    if not pills:
        failures.append("No .nav-pill elements found in .screen-nav")

    for p in pills:
        href = p["href"]
        idx = p["index"]
        # Click the pill
        exists = cdp.eval_js(f"Boolean(document.querySelector({json.dumps(href)}))")
        if not exists:
            failures.append(f"Nav pill '{p['text']}' points to missing target {href}")
            pill_results.append({**p, "ok": False, "reason": "missing_target"})
            continue

        cdp.eval_js(f"document.querySelectorAll('.screen-nav .nav-pill')[{idx}].click(); true;")
        cdp.wait_scroll_settled()

        state = cdp.eval_js(
            f"""
            (() => {{
              const nav = document.querySelector('.screen-nav');
              const target = document.querySelector({json.dumps(href)});
              const navRect = nav.getBoundingClientRect();
              const tRect = target.getBoundingClientRect();
              const counter = document.getElementById('nav-counter')?.textContent?.trim() || '';
              const atBottom = Math.abs((window.scrollY + window.innerHeight) - document.documentElement.scrollHeight) <= 4;
              const pageNum = parseInt(target.dataset.page || '0', 10);
              return {{
                nav_height: Math.round(navRect.height * 10) / 10,
                nav_bottom: Math.round(navRect.bottom * 10) / 10,
                target_top: Math.round(tRect.top * 10) / 10,
                target_bottom: Math.round(tRect.bottom * 10) / 10,
                scroll_margin_top: getComputedStyle(target).scrollMarginTop,
                counter: counter,
                expected_counter: `P. ${{String(pageNum).padStart(2, '0')}} / 29`,
                at_bottom: atBottom,
                inner_height: window.innerHeight
              }};
            }})()
            """
        )

        masked = state["target_top"] < state["nav_bottom"] - 2
        in_position = (state["target_top"] <= state["nav_bottom"] + 80) or (
            state["at_bottom"] and state["target_top"] < state["inner_height"] and state["target_bottom"] > state["nav_bottom"]
        )
        counter_ok = state["counter"] == state["expected_counter"]

        ok = (not masked) and in_position and counter_ok
        reasons = []
        if masked:
            reasons.append(f"masked by .screen-nav (target_top={state['target_top']} < nav_bottom={state['nav_bottom']})")
        if not in_position:
            reasons.append(f"scroll missed target (target_top={state['target_top']}, nav_bottom={state['nav_bottom']}, at_bottom={state['at_bottom']})")
        if not counter_ok:
            reasons.append(f"counter mismatch: got '{state['counter']}', expected '{state['expected_counter']}'")
        if reasons:
            failures.append(f"Nav pill '{p['text']}' ({href}): " + "; ".join(reasons))

        pill_results.append({**p, **state, "ok": ok, "reasons": reasons})

    # Test Sommaire (P03) clickable links
    toc_links = cdp.eval_js(
        """
        [...document.querySelectorAll('#page-03 a[href^="#page-"]')].map((a, i) => ({
          index: i,
          href: a.getAttribute('href') || '',
          text: (a.textContent || '').trim().slice(0, 60)
        }))
        """
    )
    toc_results: list[dict[str, Any]] = []
    if not toc_links:
        failures.append("No clickable anchor links found in Sommaire (#page-03)")

    for item in toc_links:
        href = item["href"]
        idx = item["index"]
        # Scroll to Sommaire first so clicking is realistic
        cdp.eval_js("document.getElementById('page-03').scrollIntoView({behavior:'auto', block:'start'}); true;")
        cdp.wait_scroll_settled(max_wait=1.0, stable_for=0.15)
        cdp.eval_js(f"document.querySelectorAll('#page-03 a[href^=\"#page-\"]')[{idx}].click(); true;")
        cdp.wait_scroll_settled()

        state = cdp.eval_js(
            f"""
            (() => {{
              const nav = document.querySelector('.screen-nav');
              const target = document.querySelector({json.dumps(href)});
              if (!target) return {{ exists: false }};
              const navRect = nav.getBoundingClientRect();
              const tRect = target.getBoundingClientRect();
              const counter = document.getElementById('nav-counter')?.textContent?.trim() || '';
              const atBottom = Math.abs((window.scrollY + window.innerHeight) - document.documentElement.scrollHeight) <= 4;
              const pageNum = parseInt(target.dataset.page || '0', 10);
              return {{
                exists: true,
                nav_bottom: Math.round(navRect.bottom * 10) / 10,
                target_top: Math.round(tRect.top * 10) / 10,
                target_bottom: Math.round(tRect.bottom * 10) / 10,
                counter: counter,
                expected_counter: `P. ${{String(pageNum).padStart(2, '0')}} / 29`,
                at_bottom: atBottom,
                inner_height: window.innerHeight
              }};
            }})()
            """
        )
        if not state.get("exists"):
            failures.append(f"Sommaire link {href} target missing")
            toc_results.append({**item, "ok": False, "reasons": ["missing_target"]})
            continue
        masked = state["target_top"] < state["nav_bottom"] - 2
        in_position = (state["target_top"] <= state["nav_bottom"] + 80) or (
            state["at_bottom"] and state["target_top"] < state["inner_height"] and state["target_bottom"] > state["nav_bottom"]
        )
        counter_ok = state["counter"] == state["expected_counter"]
        reasons = []
        if masked:
            reasons.append(f"masked by .screen-nav (target_top={state['target_top']} < nav_bottom={state['nav_bottom']})")
        if not in_position:
            reasons.append(f"scroll missed target (target_top={state['target_top']}, nav_bottom={state['nav_bottom']})")
        if not counter_ok:
            reasons.append(f"counter '{state['counter']}' != '{state['expected_counter']}'")
        if reasons:
            failures.append(f"Sommaire link {href}: " + "; ".join(reasons))
        toc_results.append({**item, **state, "ok": len(reasons) == 0, "reasons": reasons})

    # Also verify clicking nav pills & Sommaire links while Double page mode is active (1440x900 & 1280x800)
    spread_nav_checks: list[dict[str, Any]] = []
    for vw, vh in [(1440, 900), (1280, 800)]:
        cdp.set_viewport(vw, vh)
        cdp.navigate(base_url)
        cdp.eval_js("document.getElementById('btn-spread').click(); true;")
        cdp.wait_scroll_settled(max_wait=0.8, stable_for=0.15)
        for href, exp_counter in [("#page-02", "P. 02–03 / 29"), ("#page-13", "P. 12–13 / 29"), ("#page-28", "P. 28 / 29")]:
            cdp.eval_js(f"document.querySelector('.screen-nav a[href=\"{href}\"]').click(); true;")
            cdp.wait_scroll_settled()
            st = cdp.eval_js(
                f"""
                (() => {{
                  const nav = document.querySelector('.screen-nav');
                  const target = document.querySelector({json.dumps(href)});
                  const navRect = nav.getBoundingClientRect();
                  const tRect = target.getBoundingClientRect();
                  const atBottom = Math.abs((window.scrollY + window.innerHeight) - document.documentElement.scrollHeight) <= 4;
                  return {{
                    nav_bottom: +(navRect.bottom).toFixed(1),
                    target_top: +(tRect.top).toFixed(1),
                    counter: document.getElementById('nav-counter')?.textContent?.trim() || '',
                    at_bottom: atBottom
                  }};
                }})()
                """
            )
            masked = st["target_top"] < st["nav_bottom"] - 2
            cnt_ok = st["counter"] == exp_counter
            if masked:
                failures.append(f"Spread nav ({vw}x{vh}) {href}: masked by .screen-nav (top={st['target_top']} < nav_bottom={st['nav_bottom']})")
            if not cnt_ok:
                failures.append(f"Spread nav ({vw}x{vh}) {href}: counter '{st['counter']}' != '{exp_counter}'")
            spread_nav_checks.append({"viewport": f"{vw}x{vh}", "href": href, **st, "expected_counter": exp_counter, "ok": (not masked) and cnt_ok})

    if cdp.console_errors or cdp.js_exceptions:
        failures.append(f"Runtime errors during nav/TOC test: console={cdp.console_errors}, exc={cdp.js_exceptions}")

    return make_result(
        "2. Barre de navigation (.screen-nav) & liens Sommaire (P03)",
        len(failures) == 0,
        {
            "pills_tested": len(pill_results),
            "pills_passed": sum(1 for r in pill_results if r["ok"]),
            "toc_links_tested": len(toc_results),
            "toc_links_passed": sum(1 for r in toc_results if r["ok"]),
            "spread_nav_checks": spread_nav_checks,
            "pills": pill_results,
            "toc_links": toc_results,
        },
        failures,
    )


def test_3_buttons_and_keyboard(cdp: ChromeCDP, base_url: str) -> dict[str, Any]:
    cdp.clear_errors()
    cdp.set_viewport(1440, 900)
    cdp.navigate(base_url)

    failures: list[str] = []
    single_trace: list[dict[str, Any]] = []
    spread_trace: list[dict[str, Any]] = []

    def get_counter() -> str:
        return str(cdp.eval_js("document.getElementById('nav-counter').textContent.trim()"))

    def click_btn(btn_id: str) -> str:
        cdp.eval_js(f"document.getElementById({json.dumps(btn_id)}).click(); true;")
        cdp.wait_scroll_settled()
        return get_counter()

    def key_step(direction: str) -> str:
        if direction == "right":
            cdp.press_key("ArrowRight", "ArrowRight", 39)
        else:
            cdp.press_key("ArrowLeft", "ArrowLeft", 37)
        cdp.wait_scroll_settled()
        return get_counter()

    # --- (a) Single-page mode ---
    c0 = get_counter()
    single_trace.append({"action": "initial", "got": c0, "expected": "P. 01 / 29"})
    if c0 != "P. 01 / 29":
        failures.append(f"Single mode initial counter '{c0}' != 'P. 01 / 29'")

    # Lower bound checks at P01
    c_lb1 = click_btn("btn-prev")
    single_trace.append({"action": "btn-prev@P01", "got": c_lb1, "expected": "P. 01 / 29"})
    if c_lb1 != "P. 01 / 29":
        failures.append(f"Single mode lower bound btn-prev: got '{c_lb1}'")
    c_lb2 = key_step("left")
    single_trace.append({"action": "ArrowLeft@P01", "got": c_lb2, "expected": "P. 01 / 29"})
    if c_lb2 != "P. 01 / 29":
        failures.append(f"Single mode lower bound ArrowLeft: got '{c_lb2}'")

    # Step forward/back via buttons and keyboard
    single_steps = [
        ("btn-next", "P. 02 / 29"),
        ("btn-next", "P. 03 / 29"),
        ("btn-prev", "P. 02 / 29"),
        ("btn-prev", "P. 01 / 29"),
        ("ArrowRight", "P. 02 / 29"),
        ("ArrowRight", "P. 03 / 29"),
        ("ArrowLeft", "P. 02 / 29"),
        ("ArrowLeft", "P. 01 / 29"),
    ]
    for act, exp in single_steps:
        got = click_btn(act) if act.startswith("btn-") else key_step("right" if act == "ArrowRight" else "left")
        single_trace.append({"action": act, "got": got, "expected": exp})
        if got != exp:
            failures.append(f"Single mode {act}: got '{got}', expected '{exp}'")

    # Upper bound checks at P29
    cdp.eval_js("document.getElementById('page-29').scrollIntoView({behavior:'auto', block:'start'}); true;")
    cdp.wait_scroll_settled()
    c_p29 = get_counter()
    single_trace.append({"action": "jump@P29", "got": c_p29, "expected": "P. 29 / 29"})
    if c_p29 != "P. 29 / 29":
        failures.append(f"Single mode jump to P29: got '{c_p29}'")
    c_ub1 = click_btn("btn-next")
    single_trace.append({"action": "btn-next@P29", "got": c_ub1, "expected": "P. 29 / 29"})
    if c_ub1 != "P. 29 / 29":
        failures.append(f"Single mode upper bound btn-next: got '{c_ub1}'")
    c_ub2 = key_step("right")
    single_trace.append({"action": "ArrowRight@P29", "got": c_ub2, "expected": "P. 29 / 29"})
    if c_ub2 != "P. 29 / 29":
        failures.append(f"Single mode upper bound ArrowRight: got '{c_ub2}'")
    c_p28 = click_btn("btn-prev")
    single_trace.append({"action": "btn-prev@P29", "got": c_p28, "expected": "P. 28 / 29"})
    if c_p28 != "P. 28 / 29":
        failures.append(f"Single mode btn-prev from P29: got '{c_p28}', expected 'P. 28 / 29'")

    # --- (b) Double-page mode ---
    # Return to P01 cleanly and enable Double page
    cdp.navigate(base_url)
    cdp.eval_js("document.getElementById('btn-spread').click(); true;")
    cdp.wait_scroll_settled()

    expected_spreads = [
        "P. 01 / 29",
        "P. 02–03 / 29",
        "P. 04–05 / 29",
        "P. 06–07 / 29",
        "P. 08–09 / 29",
        "P. 10–11 / 29",
        "P. 12–13 / 29",
        "P. 14–15 / 29",
        "P. 16–17 / 29",
        "P. 18–19 / 29",
        "P. 20–21 / 29",
        "P. 22–23 / 29",
        "P. 24–25 / 29",
        "P. 26–27 / 29",
        "P. 28 / 29",
        "P. 29 / 29",
    ]

    cs0 = get_counter()
    spread_trace.append({"action": "spread_init@P01", "got": cs0, "expected": expected_spreads[0]})
    if cs0 != expected_spreads[0]:
        failures.append(f"Spread mode init: got '{cs0}', expected '{expected_spreads[0]}'")

    # Lower bound in spread mode
    cs_lb = key_step("left")
    spread_trace.append({"action": "spread_ArrowLeft@P01", "got": cs_lb, "expected": "P. 01 / 29"})
    if cs_lb != "P. 01 / 29":
        failures.append(f"Spread mode lower bound ArrowLeft: got '{cs_lb}'")

    # Walk forward through ALL 16 spreads alternating btn-next and ArrowRight
    for idx in range(1, len(expected_spreads)):
        exp = expected_spreads[idx]
        use_key = (idx % 2 == 0)
        act = "ArrowRight" if use_key else "btn-next"
        got = key_step("right") if use_key else click_btn("btn-next")
        spread_trace.append({"action": f"fwd#{idx}:{act}", "got": got, "expected": exp})
        if got != exp:
            failures.append(f"Spread mode forward step #{idx} ({act}): got '{got}', expected '{exp}'")

    # Upper bound at P29 in spread mode
    cs_ub = click_btn("btn-next")
    spread_trace.append({"action": "spread_btn-next@P29", "got": cs_ub, "expected": "P. 29 / 29"})
    if cs_ub != "P. 29 / 29":
        failures.append(f"Spread mode upper bound btn-next: got '{cs_ub}'")

    # Walk back 4 spreads (P29 -> P28 -> P26–27 -> P24–25 -> P22–23) alternating btn-prev and ArrowLeft
    back_targets = ["P. 28 / 29", "P. 26–27 / 29", "P. 24–25 / 29", "P. 22–23 / 29"]
    for i, exp in enumerate(back_targets):
        use_key = (i % 2 == 1)
        act = "ArrowLeft" if use_key else "btn-prev"
        got = key_step("left") if use_key else click_btn("btn-prev")
        spread_trace.append({"action": f"back#{i+1}:{act}", "got": got, "expected": exp})
        if got != exp:
            failures.append(f"Spread mode backward step #{i+1} ({act}): got '{got}', expected '{exp}'")

    if cdp.console_errors or cdp.js_exceptions:
        failures.append(f"Runtime errors during button/keyboard test: console={cdp.console_errors}, exc={cdp.js_exceptions}")

    return make_result(
        "3. Boutons ‹ / › & clavier (Page simple + Double page)",
        len(failures) == 0,
        {"single_trace": single_trace, "spread_trace": spread_trace},
        failures,
    )


def _measure_spread_geometry(cdp: ChromeCDP) -> dict[str, Any]:
    return cdp.eval_js(
        """
        (() => {
          const r = (el) => {
            const b = el.getBoundingClientRect();
            return {
              left: +(b.left).toFixed(2),
              right: +(b.right).toFixed(2),
              top: +(b.top).toFixed(2),
              bottom: +(b.bottom).toFixed(2),
              width: +(b.width).toFixed(2),
              height: +(b.height).toFixed(2)
            };
          };
          const stage = document.getElementById('magazine-stage');
          const btn = document.getElementById('btn-spread');
          return {
            inner_width: window.innerWidth,
            client_width: document.documentElement.clientWidth,
            scroll_width: document.documentElement.scrollWidth,
            body_scroll_width: document.body.scrollWidth,
            view_spread: document.body.classList.contains('view-spread'),
            spread_scale: getComputedStyle(document.documentElement).getPropertyValue('--spread-scale').trim(),
            single_scale: getComputedStyle(document.documentElement).getPropertyValue('--single-scale').trim(),
            stage_zoom: getComputedStyle(stage).zoom,
            stage_display: getComputedStyle(stage).display,
            btn_text: btn ? btn.textContent.trim() : '',
            btn_aria_pressed: btn ? btn.getAttribute('aria-pressed') : null,
            btn_active_class: btn ? btn.classList.contains('nav-btn--active') : false,
            p01: r(document.getElementById('page-01')),
            p02: r(document.getElementById('page-02')),
            p03: r(document.getElementById('page-03')),
            p12: r(document.getElementById('page-12')),
            p13: r(document.getElementById('page-13')),
            p28: r(document.getElementById('page-28')),
            p29: r(document.getElementById('page-29'))
          };
        })()
        """
    )


def test_4_spread_and_viewports(cdp: ChromeCDP, base_url: str) -> dict[str, Any]:
    cdp.clear_errors()
    failures: list[str] = []
    viewport_reports: dict[str, Any] = {}

    # --- (a) Toggle ON / OFF verification at 1440x900 ---
    cdp.set_viewport(1440, 900)
    cdp.navigate(base_url)
    t0 = _measure_spread_geometry(cdp)
    if t0["view_spread"] is not False or t0["btn_text"] != "Double page" or t0["btn_aria_pressed"] != "false":
        failures.append(f"Initial spread toggle state invalid: view_spread={t0['view_spread']}, text='{t0['btn_text']}', aria={t0['btn_aria_pressed']}")

    cdp.eval_js("document.getElementById('btn-spread').click(); true;")
    cdp.wait_scroll_settled(max_wait=1.0, stable_for=0.15)
    t1 = _measure_spread_geometry(cdp)
    if t1["view_spread"] is not True or t1["btn_text"] != "Page simple" or t1["btn_aria_pressed"] != "true":
        failures.append(f"Toggle ON state invalid: view_spread={t1['view_spread']}, text='{t1['btn_text']}', aria={t1['btn_aria_pressed']}")

    cdp.eval_js("document.getElementById('btn-spread').click(); true;")
    cdp.wait_scroll_settled(max_wait=1.0, stable_for=0.15)
    t2 = _measure_spread_geometry(cdp)
    if t2["view_spread"] is not False or t2["btn_text"] != "Double page" or t2["btn_aria_pressed"] != "false":
        failures.append(f"Toggle OFF state invalid: view_spread={t2['view_spread']}, text='{t2['btn_text']}', aria={t2['btn_aria_pressed']}")

    # --- (b) Spread geometry on 4 real screen sizes ---
    def check_spread_geom(label: str, g: dict[str, Any]) -> list[str]:
        errs: list[str] = []
        vw = g["inner_width"]
        cw = g["client_width"]
        sw = g["scroll_width"]
        p1, p2, p3, p12, p13, p28, p29 = g["p01"], g["p02"], g["p03"], g["p12"], g["p13"], g["p28"], g["p29"]

        if sw > vw + 2:
            errs.append(f"[{label}] horizontal overflow: scrollWidth={sw} > innerWidth={vw}")
        if abs(p2["top"] - p3["top"]) >= 5:
            errs.append(f"[{label}] P02 & P03 not aligned vertically: p2.top={p2['top']}, p3.top={p3['top']}")
        if p3["left"] < p2["right"] - 2:
            errs.append(f"[{label}] P03 overlaps or not right of P02: p2.right={p2['right']}, p3.left={p3['left']}")
        if p2["left"] < -0.5:
            errs.append(f"[{label}] P02 clipped on left: p2.left={p2['left']}")
        if p3["right"] > vw + 2:
            errs.append(f"[{label}] P03 clipped on right: p3.right={p3['right']} > innerWidth={vw}")
        # Interior spread P12-P13
        if abs(p12["top"] - p13["top"]) >= 5 or p13["left"] < p12["right"] - 2:
            errs.append(f"[{label}] P12 & P13 not side-by-side: p12={p12}, p13={p13}")
        # P01 cover centered alone
        p1_center = (p1["left"] + p1["right"]) / 2.0
        if abs(p1_center - cw / 2.0) > 8.0:
            errs.append(f"[{label}] P01 cover not centered: center={p1_center:.1f} vs cw/2={cw/2:.1f}")
        if p1["bottom"] >= p2["top"]:
            errs.append(f"[{label}] P01 cover not alone on row: p1.bottom={p1['bottom']} >= p2.top={p2['top']}")
        # P29 back cover centered alone
        p29_center = (p29["left"] + p29["right"]) / 2.0
        if abs(p29_center - cw / 2.0) > 8.0:
            errs.append(f"[{label}] P29 back cover not centered: center={p29_center:.1f} vs cw/2={cw/2:.1f}")
        if p28["bottom"] >= p29["top"]:
            errs.append(f"[{label}] P29 back cover not alone on row: p28.bottom={p28['bottom']} >= p29.top={p29['top']}")
        return errs

    for w, h in [(1920, 1080), (1440, 900), (1280, 800), (800, 900)]:
        label = f"spread_{w}x{h}"
        cdp.set_viewport(w, h)
        cdp.navigate(base_url)
        cdp.eval_js("document.getElementById('btn-spread').click(); true;")
        cdp.wait_scroll_settled(max_wait=1.0, stable_for=0.15)
        g = _measure_spread_geometry(cdp)
        errs = check_spread_geom(label, g)
        failures.extend(errs)
        viewport_reports[label] = {"ok": len(errs) == 0, "errors": errs, "metrics": g}

    # --- (c) Dynamic resize 1920 -> 1280 -> 1440 while Double page is active ---
    cdp.set_viewport(1920, 1080)
    cdp.navigate(base_url)
    cdp.eval_js("document.getElementById('btn-spread').click(); true;")
    cdp.wait_scroll_settled(max_wait=0.8, stable_for=0.15)
    resize_reports: list[dict[str, Any]] = []
    for w, h in [(1920, 1080), (1280, 800), (1440, 900)]:
        cdp.set_viewport(w, h)
        g = _measure_spread_geometry(cdp)
        rlabel = f"dynamic_resize_{w}x{h}"
        errs = check_spread_geom(rlabel, g)
        failures.extend(errs)
        resize_reports.append({"viewport": f"{w}x{h}", "ok": len(errs) == 0, "errors": errs, "spread_scale": g["spread_scale"], "scroll_width": g["scroll_width"], "inner_width": g["inner_width"], "p02": g["p02"], "p03": g["p03"]})

    # --- (d) Single-page mode on narrow viewport 800x900 ---
    cdp.set_viewport(800, 900)
    cdp.navigate(base_url)
    g800 = _measure_spread_geometry(cdp)
    s800_errs: list[str] = []
    if g800["scroll_width"] > g800["inner_width"] + 2:
        s800_errs.append(f"[single_800x900] horizontal overflow: scrollWidth={g800['scroll_width']} > innerWidth={g800['inner_width']}")
    if g800["p02"]["left"] < -0.5 or g800["p02"]["right"] > g800["inner_width"] + 2:
        s800_errs.append(f"[single_800x900] P02 horizontally clipped: left={g800['p02']['left']}, right={g800['p02']['right']}, innerWidth={g800['inner_width']}")
    failures.extend(s800_errs)
    viewport_reports["single_800x900"] = {"ok": len(s800_errs) == 0, "errors": s800_errs, "metrics": g800}

    if cdp.console_errors or cdp.js_exceptions:
        failures.append(f"Runtime errors during spread/viewport test: console={cdp.console_errors}, exc={cdp.js_exceptions}")

    return make_result(
        "4. Mode Double page & Responsive (4 viewports + resize dynamique + 800px simple)",
        len(failures) == 0,
        {
            "toggle_check": {"initial": t0["btn_text"], "on": t1["btn_text"], "off": t2["btn_text"]},
            "viewports": viewport_reports,
            "dynamic_resize": resize_reports,
        },
        failures,
    )


def test_5_justification_and_audit(cdp: ChromeCDP, base_url: str) -> dict[str, Any]:
    cdp.clear_errors()
    cdp.set_viewport(1440, 900)
    cdp.navigate(f"{base_url}?audit=1")

    # Wait for #audit-report to be populated by runAudit()
    audit_json_str = None
    for _ in range(50):
        audit_json_str = cdp.eval_js("document.getElementById('audit-report')?.textContent?.trim() || ''")
        if audit_json_str and audit_json_str.startswith("{"):
            break
        time.sleep(0.15)

    failures: list[str] = []
    audit_data: dict[str, Any] = {}
    if not audit_json_str:
        failures.append("?audit=1 did not populate #audit-report")
    else:
        audit_data = json.loads(audit_json_str)
        if audit_data.get("page_count") != 29:
            failures.append(f"?audit=1 page_count={audit_data.get('page_count')} != 29")
        if audit_data.get("overflow_pages"):
            failures.append(f"?audit=1 overflow detected on pages: {audit_data['overflow_pages']}")
        for pr in audit_data.get("pages", []):
            if pr.get("overflow_y", 0) > 0 or pr.get("overflow_x", 0) > 0:
                failures.append(f"?audit=1 P{pr['page']:02d} overflow_y={pr['overflow_y']}px overflow_x={pr['overflow_x']}px")
        if audit_data.get("broken_images_count", 0) > 0:
            failures.append(f"?audit=1 broken_images_count={audit_data['broken_images_count']}")

    typo = cdp.eval_js(
        """
        (() => {
          const lang = document.documentElement.getAttribute('lang') || '';
          const checkGroup = (selector) => {
            const els = [...document.querySelectorAll(selector)];
            const badJustify = [];
            const badHyphens = [];
            for (const el of els) {
              const cs = getComputedStyle(el);
              const hyph = cs.hyphens || cs.webkitHyphens || '';
              if (cs.textAlign !== 'justify') badJustify.push({ selector, text: (el.textContent || '').trim().slice(0, 40), textAlign: cs.textAlign });
              if (hyph !== 'auto') badHyphens.push({ selector, text: (el.textContent || '').trim().slice(0, 40), hyphens: hyph });
            }
            return { count: els.length, badJustify, badHyphens };
          };
          const checkNotJustified = (selector) => {
            const els = [...document.querySelectorAll(selector)];
            const wronglyJustified = [];
            for (const el of els) {
              const cs = getComputedStyle(el);
              if (cs.textAlign === 'justify') wronglyJustified.push({ selector, text: (el.textContent || '').trim().slice(0, 40), textAlign: cs.textAlign });
            }
            return { count: els.length, wronglyJustified };
          };

          return {
            lang,
            justified_groups: {
              lead_paragraph: checkGroup('.lead-paragraph'),
              body_paragraph: checkGroup('.body-paragraph'),
              prose_list_li: checkGroup('.prose-list li'),
              sidebar_body_non_sommaire: checkGroup('.mag-page:not(.page-sommaire) .sidebar-body'),
              takeaway_points: checkGroup('.tk-pt'),
              back_cover_truths: checkGroup('.bc-truth-body')
            },
            non_justified_groups: {
              headings: checkNotJustified('.article-title, .article-subhead, .cover-headline, .sommaire-title, .bc-headline, .sidebar-title, .tc-title, .tk-title'),
              decks: checkNotJustified('.article-deck, .cover-subhead, .sommaire-deck'),
              pullquotes: checkNotJustified('.pullquote-text, .pullquote-attr'),
              kpis: checkNotJustified('.stat-value, .stat-label, .stat-note'),
              tables: checkNotJustified('.editorial-table th, .editorial-table td'),
              sommaire: checkNotJustified('.page-sommaire .toc-art-title, .page-sommaire .toc-art-deck, .page-sommaire .sidebar-body, .page-sommaire .sidebar-list li')
            },
            twocol_bullet_gutters: [...document.querySelectorAll('.sidebar-list--2col')].map((ul) => {
              const cs = getComputedStyle(ul);
              const firstLi = ul.querySelector('li');
              const liCs = firstLi ? getComputedStyle(firstLi) : cs;
              const page = ul.closest('.mag-page')?.dataset?.page || '?';
              return {
                page,
                column_gap_px: parseFloat(cs.columnGap) || 0,
                padding_left_px: parseFloat(cs.paddingInlineStart || cs.paddingLeft) || 0,
                list_style_position: liCs.listStylePosition,
                text_align: liCs.textAlign
              };
            })
          };
        })()
        """
    )

    if not typo["lang"].lower().startswith("fr"):
        failures.append(f"<html lang> is '{typo['lang']}', expected 'fr' or 'fr-CA'")

    for bg in typo.get("twocol_bullet_gutters", []):
        if bg["list_style_position"] == "outside" and bg["text_align"] == "justify" and bg["column_gap_px"] < 26:
            failures.append(
                f"P{int(bg['page']):02d} .sidebar-list--2col bullet-gutter collision: "
                f"column-gap={bg['column_gap_px']}px (< 26px) with justified text & outside markers "
                f"(col-2 bullets collide with col-1 right edge)"
            )

    for gname, gres in typo["justified_groups"].items():
        if gname in ("lead_paragraph", "body_paragraph") and gres["count"] == 0:
            failures.append(f"No elements found for required justified group '{gname}'")
        if gres["badJustify"]:
            failures.append(f"Group '{gname}' has {len(gres['badJustify'])} elements without textAlign=justify: {gres['badJustify'][:2]}")
        if gres["badHyphens"]:
            failures.append(f"Group '{gname}' has {len(gres['badHyphens'])} elements without hyphens=auto: {gres['badHyphens'][:2]}")

    for gname, gres in typo["non_justified_groups"].items():
        if gres["count"] == 0:
            failures.append(f"No elements found for non-justified check '{gname}'")
        if gres["wronglyJustified"]:
            failures.append(f"Non-justified group '{gname}' has {len(gres['wronglyJustified'])} wrongly justified elements: {gres['wronglyJustified'][:2]}")

    if cdp.console_errors or cdp.js_exceptions:
        failures.append(f"Runtime errors during justification/audit test: console={cdp.console_errors}, exc={cdp.js_exceptions}")

    return make_result(
        "5. Justification gauche-droite, césure française & ?audit=1 (0 overflow)",
        len(failures) == 0,
        {
            "lang": typo["lang"],
            "justified_summary": {k: {"count": v["count"], "badJustify": len(v["badJustify"]), "badHyphens": len(v["badHyphens"])} for k, v in typo["justified_groups"].items()},
            "non_justified_summary": {k: {"count": v["count"], "wronglyJustified": len(v["wronglyJustified"])} for k, v in typo["non_justified_groups"].items()},
            "audit_overflow_pages": audit_data.get("overflow_pages", []),
            "audit_page_count": audit_data.get("page_count", 0),
            "audit_broken_images": audit_data.get("broken_images_count", -1),
        },
        failures,
    )


def test_6_print_mode(cdp: ChromeCDP, base_url: str) -> dict[str, Any]:
    cdp.clear_errors()
    cdp.set_viewport(1440, 900)
    cdp.navigate(base_url)

    failures: list[str] = []

    # (a) Spy on window.print() and click PDF button
    print_calls = cdp.eval_js(
        """
        (() => {
          window.__printSpyCount = 0;
          window.print = () => { window.__printSpyCount += 1; };
          const pdfBtn = [...document.querySelectorAll('.screen-nav button')].find(b => b.textContent.trim() === 'PDF');
          if (!pdfBtn) return -1;
          pdfBtn.click();
          return window.__printSpyCount;
        })()
        """
    )
    if print_calls != 1:
        failures.append(f"PDF button click did not trigger window.print() exactly once (got {print_calls})")

    # (b) Enable Double page mode, then emulate @media print
    cdp.eval_js("document.getElementById('btn-spread').click(); true;")
    cdp.wait_scroll_settled(max_wait=0.8, stable_for=0.15)
    spread_before = cdp.eval_js("document.body.classList.contains('view-spread')")

    cdp.send("Emulation.setEmulatedMedia", {"media": "print"})
    cdp.drain_events(0.2)

    try:
        print_state = cdp.eval_js(
            """
            (() => {
              const nav = document.querySelector('.screen-nav');
              const stage = document.getElementById('magazine-stage');
              const snow = document.getElementById('snow-layer');
              const snowBtn = document.getElementById('btn-snow');
              const navCs = getComputedStyle(nav);
              const stageCs = getComputedStyle(stage);
              const pages = [...document.querySelectorAll('.mag-page')];
              const badSizes = [];
              for (const p of pages) {
                const r = p.getBoundingClientRect();
                const w = +(r.width).toFixed(2);
                const h = +(r.height).toFixed(2);
                if (Math.abs(w - 816) > 1.0 || Math.abs(h - 1056) > 1.0) {
                  badSizes.push({ page: p.dataset.page, width: w, height: h });
                }
              }
              return {
                nav_display: navCs.display,
                snow_present: Boolean(snow),
                snow_display: snow ? getComputedStyle(snow).display : null,
                snow_btn_display: snowBtn ? getComputedStyle(snowBtn).display : null,
                stage_display: stageCs.display,
                stage_zoom: stageCs.zoom,
                page_count: pages.length,
                bad_page_sizes: badSizes,
                sample_p01: {
                  width: +pages[0].getBoundingClientRect().width.toFixed(2),
                  height: +pages[0].getBoundingClientRect().height.toFixed(2)
                }
              };
            })()
            """
        )
    finally:
        cdp.send("Emulation.setEmulatedMedia", {"media": ""})
        cdp.drain_events(0.15)

    if not spread_before:
        failures.append("Could not activate Double page mode before @media print check")
    if print_state["nav_display"] != "none":
        failures.append(f"@media print: .screen-nav display is '{print_state['nav_display']}', expected 'none'")
    if print_state["snow_present"] and print_state["snow_display"] != "none":
        failures.append(f"@media print: #snow-layer display is '{print_state['snow_display']}', expected 'none'")
    if print_state["snow_btn_display"] not in (None, "none"):
        failures.append(f"@media print: #btn-snow display is '{print_state['snow_btn_display']}', expected 'none'")
    if print_state["stage_display"] != "block":
        failures.append(f"@media print: .magazine-stage display is '{print_state['stage_display']}', expected 'block'")
    try:
        zoom_val = float(print_state["stage_zoom"])
    except (TypeError, ValueError):
        zoom_val = -1.0
    if abs(zoom_val - 1.0) > 0.001:
        failures.append(f"@media print: .magazine-stage zoom is '{print_state['stage_zoom']}', expected '1'")
    if print_state["bad_page_sizes"]:
        failures.append(f"@media print: {len(print_state['bad_page_sizes'])} page(s) not 816x1056px: {print_state['bad_page_sizes'][:5]}")
    if cdp.console_errors or cdp.js_exceptions:
        failures.append(f"Runtime errors during print mode test: console={cdp.console_errors}, exc={cdp.js_exceptions}")

    return make_result(
        "6. Mode Impression / bouton PDF (@media print sous Double page)",
        len(failures) == 0,
        {"pdf_button_print_calls": print_calls, "spread_active_before_print": spread_before, **print_state},
        failures,
    )


def test_6b_holiday_snow(cdp: ChromeCDP, base_url: str) -> dict[str, Any]:
    cdp.clear_errors()
    cdp.set_viewport(1440, 900)
    cdp.navigate(base_url)

    failures: list[str] = []

    def read_snow() -> dict[str, Any]:
        return cdp.eval_js(
            """
            (() => {
              const btn = document.getElementById('btn-snow');
              const layer = document.getElementById('snow-layer');
              const stage = document.getElementById('magazine-stage');
              const p1 = document.getElementById('page-01');
              const lCs = layer ? getComputedStyle(layer) : null;
              const sCs = stage ? getComputedStyle(stage) : null;
              const pCs = p1 ? getComputedStyle(p1) : null;
              return {
                btn_exists: Boolean(btn),
                btn_text: btn ? btn.textContent.trim() : '',
                aria_pressed: btn ? btn.getAttribute('aria-pressed') : null,
                body_snow_on: document.body.classList.contains('snow-on'),
                body_snow_off: document.body.classList.contains('snow-off'),
                layer_exists: Boolean(layer),
                layer_aria_hidden: layer ? layer.getAttribute('aria-hidden') : null,
                particles_count: layer ? layer.querySelectorAll('.sf').length : 0,
                layer_text_len: layer ? (layer.textContent || '').trim().length : -1,
                layer_pointer_events: lCs ? lCs.pointerEvents : null,
                layer_display: lCs ? lCs.display : null,
                layer_visibility: lCs ? lCs.visibility : null,
                layer_z: lCs ? lCs.zIndex : null,
                stage_z: sCs ? sCs.zIndex : null,
                page_z: pCs ? pCs.zIndex : null,
                scroll_width: document.documentElement.scrollWidth,
                inner_width: window.innerWidth
              };
            })()
            """
        )

    s_init = read_snow()
    if not s_init["btn_exists"]:
        failures.append("Missing #btn-snow button in .screen-nav")
    if not s_init["layer_exists"]:
        failures.append("Missing #snow-layer container")
    if s_init["aria_pressed"] != "true" or not s_init["body_snow_on"]:
        failures.append(f"Initial snow state not ON: aria_pressed={s_init['aria_pressed']}, snow_on={s_init['body_snow_on']}")
    if s_init["particles_count"] < 12:
        failures.append(f"Expected >= 12 snow particles (.sf), found {s_init['particles_count']}")
    if s_init["layer_text_len"] != 0:
        failures.append(f"#snow-layer must have 0 text characters (found {s_init['layer_text_len']})")
    if s_init["layer_pointer_events"] != "none":
        failures.append(f"#snow-layer pointer-events='{s_init['layer_pointer_events']}', expected 'none'")
    if s_init["layer_aria_hidden"] != "true":
        failures.append(f"#snow-layer aria-hidden='{s_init['layer_aria_hidden']}', expected 'true'")
    try:
        lz = int(s_init["layer_z"])
        sz = int(s_init["stage_z"]) if s_init["stage_z"] not in (None, "auto") else int(s_init["page_z"] or 0)
        if lz >= sz and sz > 0:
            failures.append(f"#snow-layer z-index ({lz}) must be strictly below stage/page z-index ({sz})")
    except (TypeError, ValueError):
        pass
    if s_init["scroll_width"] > s_init["inner_width"] + 2:
        failures.append(f"Horizontal overflow with snow ON: scrollWidth={s_init['scroll_width']} > innerWidth={s_init['inner_width']}")

    # Toggle OFF
    cdp.eval_js("document.getElementById('btn-snow').click(); true;")
    cdp.drain_events(0.15)
    s_off = read_snow()
    if s_off["aria_pressed"] != "false" or not s_off["body_snow_off"] or s_off["body_snow_on"]:
        failures.append(f"Snow toggle OFF failed: aria={s_off['aria_pressed']}, snow_off={s_off['body_snow_off']}")
    if s_off["layer_visibility"] != "hidden":
        failures.append(f"Snow layer visibility when OFF is '{s_off['layer_visibility']}', expected 'hidden'")

    # Toggle back ON
    cdp.eval_js("document.getElementById('btn-snow').click(); true;")
    cdp.drain_events(0.15)
    s_on2 = read_snow()
    if s_on2["aria_pressed"] != "true" or not s_on2["body_snow_on"]:
        failures.append(f"Snow toggle back ON failed: aria={s_on2['aria_pressed']}, snow_on={s_on2['body_snow_on']}")
    if s_on2["layer_visibility"] != "visible":
        failures.append(f"Snow layer visibility when back ON is '{s_on2['layer_visibility']}', expected 'visible'")

    # Test prefers-reduced-motion: reduce
    cdp.send("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]})
    try:
        cdp.navigate(base_url)
        s_red = read_snow()
    finally:
        cdp.send("Emulation.setEmulatedMedia", {"features": []})
        cdp.drain_events(0.15)

    if s_red["layer_display"] != "none":
        failures.append(f"Under prefers-reduced-motion: reduce, #snow-layer display is '{s_red['layer_display']}', expected 'none'")
    if s_red["aria_pressed"] != "false":
        failures.append(f"Under prefers-reduced-motion: reduce, #btn-snow aria-pressed is '{s_red['aria_pressed']}', expected 'false'")

    if cdp.console_errors or cdp.js_exceptions:
        failures.append(f"Runtime errors during snow test: console={cdp.console_errors}, exc={cdp.js_exceptions}")

    return make_result(
        "6b. Ambiance Noël (#btn-snow / .snow-layer / prefers-reduced-motion)",
        len(failures) == 0,
        {"initial": s_init, "toggled_off": s_off, "toggled_on": s_on2, "reduced_motion": s_red},
        failures,
    )


def test_7_capture_screenshots(cdp: ChromeCDP, base_url: str, shots_dir: Path) -> dict[str, Any]:
    cdp.clear_errors()
    shots_dir.mkdir(parents=True, exist_ok=True)
    captured: list[dict[str, Any]] = []
    failures: list[str] = []

    cdp.set_viewport(1440, 900)
    cdp.navigate(base_url)
    is_noel = bool(cdp.eval_js("document.body.classList.contains('theme-noel')"))

    specs = [
        ("spread_1440x900_p02_p03.png", 1440, 900, True, "page-02", "Mode Double page 1440x900 — P02-P03"),
        ("spread_1440x900_p12_p13.png", 1440, 900, True, "page-12", "Mode Double page 1440x900 — P12-P13"),
        ("spread_1280x800_p02_p03.png", 1280, 800, True, "page-02", "Mode Double page 1280x800 — P02-P03"),
        ("single_1440x900_p06_justified.png", 1440, 900, False, "page-06", "Mode Page simple justifié 1440x900 — P06"),
        ("single_800x900_p02.png", 800, 900, False, "page-02", "Mode Page simple étroit 800x900 — P02"),
    ]
    if is_noel:
        specs.insert(0, ("noel_cover_1440x900_p01.png", 1440, 900, False, "page-01", "Couverture Noël 1440x900 — P01 + Neige"))
        specs.append(("noel_backcover_1440x900_p29.png", 1440, 900, False, "page-29", "4e de couverture Noël 1440x900 — P29"))

    for fname, w, h, spread, target_id, desc in specs:
        cdp.set_viewport(w, h)
        cdp.navigate(base_url)
        if spread:
            cdp.eval_js("document.getElementById('btn-spread').click(); true;")
            cdp.wait_scroll_settled(max_wait=0.8, stable_for=0.15)
        cdp.eval_js(f"document.getElementById({json.dumps(target_id)}).scrollIntoView({{behavior:'auto', block:'start'}}); true;")
        cdp.wait_scroll_settled(max_wait=1.0, stable_for=0.2)
        out_path = shots_dir / fname
        cdp.screenshot(out_path)
        size = out_path.stat().st_size if out_path.is_file() else 0
        if size < 10_000:
            failures.append(f"Screenshot {fname} too small ({size} bytes)")
        captured.append({"file": str(out_path), "viewport": f"{w}x{h}", "spread": spread, "target": target_id, "description": desc, "bytes": size})

    return make_result(
        "7. Captures PNG réelles Chrome (prêtes pour inspection visuelle)",
        len(failures) == 0,
        {"screenshots": captured},
        failures,
    )


# ---------------------------------------------------------------------------
# Report Generation
# ---------------------------------------------------------------------------

def render_markdown_report(report: dict[str, Any]) -> str:
    ver_label = Path(report["target_html"]).parent.name
    lines: list[str] = []
    lines.append(f"# Rapport QA HTML Interactif — HORIZON AGENTIQUE ({ver_label})")
    lines.append("")
    lines.append(f"- **Cible testée** : `{report['target_html']}`")
    lines.append(f"- **Navigateur** : Chrome headless (`--remote-debugging-port` CDP)")
    lines.append(f"- **Horodatage** : `{report['timestamp']}`")
    lines.append(f"- **Verdict global** : **{report['overall_status']}** ({report['passed_count']}/{report['total_count']} groupes PASS)")
    lines.append("")
    lines.append("## Synthèse par fonctionnalité")
    lines.append("")
    lines.append("| # | Test | Statut | Détails clés |")
    lines.append("|---|---|---|---|")
    for idx, t in enumerate(report["tests"], 1):
        badge = "**PASS**" if t["passed"] else "**FAIL**"
        if t["failures"]:
            summary = "; ".join(t["failures"][:2])
        else:
            d = t["details"]
            if "page_count" in d and "protocol" in d:
                summary = f"{d['page_count']} pages, {d['unique_assets_count']} actifs OK, {d['loaded_fonts_count']} fontes, 0 erreur JS"
            elif "pills_tested" in d:
                summary = f"{d['pills_passed']}/{d['pills_tested']} pilules nav + {d['toc_links_passed']}/{d['toc_links_tested']} liens Sommaire OK"
            elif "spread_trace" in d:
                summary = f"{len(d['single_trace'])} pas Page simple + {len(d['spread_trace'])} pas Double page (boutons + clavier)"
            elif "viewports" in d:
                scales = ", ".join(f"{k.replace('spread_','')}:{v['metrics']['spread_scale']}" for k, v in d["viewports"].items() if k.startswith("spread_"))
                summary = f"4 viewports + 3 resizes + 800px simple OK (scales: {scales})"
            elif "justified_summary" in d:
                summary = f"lang={d['lang']}, 0 overflow sur {d['audit_page_count']} pages, justification + césure conformes"
            elif "nav_display" in d:
                snow_part = f", snow={d['snow_display']}" if d.get("snow_present") else ""
                summary = f"window.print() OK, nav={d['nav_display']}{snow_part}, stage={d['stage_display']}/zoom={d['stage_zoom']}, 29×(816×1056px)"
            elif "reduced_motion" in d:
                summary = f"#btn-snow ON→OFF→ON OK, {d['initial']['particles_count']} particules CSS (pointer-events=none, z={d['initial']['layer_z']}), reduced-motion=none"
            elif "screenshots" in d:
                summary = f"{len(d['screenshots'])} captures PNG générées"
            else:
                summary = "OK"
        lines.append(f"| {idx} | {t['name']} | {badge} | {summary} |")

    # Viewport matrix table
    t4 = next((t for t in report["tests"] if t["name"].startswith("4.")), None)
    if t4:
        lines.append("")
        lines.append("## Matrice géométrique Double page & Responsive")
        lines.append("")
        lines.append("| Scénario | Statut | `scrollWidth` / `innerWidth` | `--spread-scale` / `--single-scale` | P02 (`left..right`) | P03 (`left..right`) | `|P02.top - P03.top|` |")
        lines.append("|---|---|---|---|---|---|---|")
        for label, vr in t4["details"]["viewports"].items():
            m = vr["metrics"]
            st = "PASS" if vr["ok"] else "FAIL"
            sc = m["spread_scale"] if m["view_spread"] else m["single_scale"]
            dy = abs(m["p02"]["top"] - m["p03"]["top"])
            lines.append(
                f"| `{label}` | **{st}** | {m['scroll_width']} / {m['inner_width']} | `{sc}` | "
                f"{m['p02']['left']}..{m['p02']['right']} | {m['p03']['left']}..{m['p03']['right']} | {dy:.1f} px |"
            )

    # Failures section if any
    all_fails = [(t["name"], f) for t in report["tests"] for f in t["failures"]]
    if all_fails:
        lines.append("")
        lines.append("## Défauts relevés")
        lines.append("")
        for tname, fmsg in all_fails:
            lines.append(f"- **{tname}** : {fmsg}")

    # Screenshots section
    t7 = next((t for t in report["tests"] if t["name"].startswith("7.")), None)
    if t7:
        lines.append("")
        lines.append("## Captures PNG générées")
        lines.append("")
        for s in t7["details"]["screenshots"]:
            lines.append(f"- `{s['file']}` — {s['description']} ({s['bytes']} octets)")

    lines.append("")
    return "\n".join(lines)


def run_suite(version_dir: Path, screenshots_dir: Path) -> int:
    version_dir = version_dir.resolve()
    html_path = version_dir / "magazine.html"
    if not html_path.is_file():
        print(f"[error] Missing {html_path}", file=sys.stderr)
        return 2
    if not Path(CHROME_PATH).is_file():
        print(f"[error] Chrome not found at {CHROME_PATH}", file=sys.stderr)
        return 2

    serve_root = version_dir.parent
    rel_html = f"{version_dir.name}/magazine.html"
    file_url = html_path.as_uri()

    tests: list[dict[str, Any]] = []
    with LocalStaticServer(serve_root) as srv:
        http_url = f"http://127.0.0.1:{srv.port}/{rel_html}"
        with ChromeCDP(CHROME_PATH, width=1440, height=900) as cdp:
            print(f"[qa] Running test 1a (HTTP): {http_url}")
            tests.append(test_1_health_and_assets(cdp, http_url, "HTTP"))

            print(f"[qa] Running test 1b (file:///): {file_url}")
            tests.append(test_1_health_and_assets(cdp, file_url, "file:///"))

            print("[qa] Running test 2 (Navigation pills & Sommaire TOC links)...")
            tests.append(test_2_navigation_and_toc(cdp, http_url))

            print("[qa] Running test 3 (Prev/Next buttons & Keyboard arrows — Single + Spread)...")
            tests.append(test_3_buttons_and_keyboard(cdp, http_url))

            print("[qa] Running test 4 (Double page mode across 4 viewports + dynamic resize + 800px single)...")
            tests.append(test_4_spread_and_viewports(cdp, http_url))

            print("[qa] Running test 5 (Justification, French hyphenation & ?audit=1)...")
            tests.append(test_5_justification_and_audit(cdp, http_url))

            print("[qa] Running test 6 (Print mode / PDF button & @media print)...")
            tests.append(test_6_print_mode(cdp, http_url))

            has_snow = ("noel" in version_dir.name.lower()) or bool(
                cdp.eval_js("Boolean(document.getElementById('btn-snow'))")
            )
            if has_snow:
                print("[qa] Running test 6b (Holiday snow toggle #btn-snow & prefers-reduced-motion)...")
                tests.append(test_6b_holiday_snow(cdp, http_url))

            print(f"[qa] Running test 7 (Browser screenshots -> {screenshots_dir})...")
            tests.append(test_7_capture_screenshots(cdp, http_url, screenshots_dir))

    passed_count = sum(1 for t in tests if t["passed"])
    total_count = len(tests)
    overall_pass = passed_count == total_count

    report = {
        "target_html": str(html_path),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "overall_status": "PASS" if overall_pass else "FAIL",
        "passed_count": passed_count,
        "total_count": total_count,
        "tests": tests,
    }

    json_out = version_dir / "html_test_report.json"
    md_out = version_dir / "html_test_report.md"
    json_out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    md_out.write_text(render_markdown_report(report), encoding="utf-8")

    print("\n=== HTML INTERACTIVE QA SUMMARY ===")
    for t in tests:
        print(f"  [{t['status']}] {t['name']}")
        for f in t["failures"]:
            print(f"         -> {f}")
    print(f"\nOverall: {report['overall_status']} ({passed_count}/{total_count})")
    print(f"Reports: {md_out} & {json_out}")
    return 0 if overall_pass else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="End-to-end Chrome CDP QA suite for HORIZON AGENTIQUE HTML.")
    parser.add_argument("version_dir", nargs="?", default="magazine/v3", help="Target version directory")
    parser.add_argument(
        "--screenshots-dir",
        default=r"C:\Users\agbru\.gemini\antigravity\brain\4038e7e7-d04d-495f-9cee-c8ba61bd7b52\scratch\screenshots",
        help="Directory to write real browser PNG screenshots",
    )
    args = parser.parse_args()
    return run_suite(Path(args.version_dir), Path(args.screenshots_dir))


if __name__ == "__main__":
    sys.exit(main())
