"""Reproducible builder for See2Hear's single general-audience README animation.

Generates ONE calm, 2x Retina, minimal-word looping GIF for `README.md` plus a
reduced-motion static poster for `live_demo.gif`:
  1. `Report/gif/system_pipeline.gif`   (1920x820 @ 2x Retina, 15 fps, 16.0 s)
     — Unified steel-blue/slate style, ~16 words total, 4 clear steps:
       (1) Human & Robot conversation -> (2) Phone sweeping + guiding haptics ->
       (3) Center & reading on phone -> (4) Spoken feedback from Robot.
  2. `Report/png/live_demo_poster.png`  (reduced-motion static fallback for live_demo.gif)

Uses ONLY Python 3 stdlib + headless Google Chrome (CDP) + ffmpeg.

Usage:
    python3 Report/scripts/build_readme_animations.py
"""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

from academic_kit import (
    CHROME_BIN,
    GIF_OUT,
    ICON_SHAPES,
    PNG_OUT,
    REPO_ROOT,
    _encode_image_for_svg,
    load_latin_modern_css,
)

FRAME_SWEEP = REPO_ROOT / "test_data" / "vision" / "frames" / "frame_000178.png"
FRAME_STOP = REPO_ROOT / "test_data" / "vision" / "frames" / "frame_000159.png"


# ----------------------------------------------------------------------
# Minimal pure-stdlib Chrome DevTools Protocol (CDP) WebSocket client
# ----------------------------------------------------------------------


class _CDPClient:
    def __init__(self, ws_url: str, timeout: float = 30.0) -> None:
        m = re.match(r"^ws://([^/:]+):(\d+)(/.*)$", ws_url)
        if not m:
            raise ValueError(f"Unexpected WebSocket URL: {ws_url}")
        host, port, path = m.group(1), int(m.group(2)), m.group(3)
        self.sock = socket.create_connection((host, port), timeout=timeout)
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
        resp = b""
        while b"\r\n\r\n" not in resp:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("WebSocket handshake closed unexpectedly")
            resp += chunk
        if b"101 " not in resp.split(b"\r\n", 1)[0]:
            raise ConnectionError(f"WebSocket upgrade failed: {resp[:200]!r}")
        self._buf = resp.split(b"\r\n\r\n", 1)[1]
        self._next_id = 1

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(max(65536, n - len(self._buf)))
            if not chunk:
                raise ConnectionError("WebSocket closed mid-frame")
            self._buf += chunk
        out, self._buf = self._buf[:n], self._buf[n:]
        return out

    def _send_text(self, payload: str) -> None:
        data = payload.encode("utf-8")
        mask = os.urandom(4)
        length = len(data)
        header = bytearray([0x81])
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
        self.sock.sendall(bytes(header) + masked)

    def _recv_message(self) -> str:
        chunks: list[bytes] = []
        while True:
            b0, b1 = self._recv_exact(2)
            fin = (b0 & 0x80) != 0
            opcode = b0 & 0x0F
            masked = (b1 & 0x80) != 0
            length = b1 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            mask = self._recv_exact(4) if masked else b""
            payload = self._recv_exact(length)
            if masked:
                payload = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
            if opcode == 0x8:
                raise ConnectionError("WebSocket closed by Chrome")
            if opcode == 0x9:
                continue
            chunks.append(payload)
            if fin:
                return b"".join(chunks).decode("utf-8")

    def call(self, method: str, params: dict | None = None) -> dict:
        cid = self._next_id
        self._next_id += 1
        msg = {"id": cid, "method": method}
        if params:
            msg["params"] = params
        self._send_text(json.dumps(msg))
        while True:
            raw = self._recv_message()
            obj = json.loads(raw)
            if obj.get("id") == cid:
                if "error" in obj:
                    raise RuntimeError(f"CDP {method} failed: {obj['error']}")
                return obj.get("result", {})

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


def _data_uri(path: Path, max_dim: int = 800) -> str:
    mime, b64 = _encode_image_for_svg(path, max_dim=max_dim)
    return f"data:{mime};base64,{b64}"


def _icon_svg(name: str, cx: float, cy: float, color: str, scale: float = 0.8, sw: float = 1.8) -> str:
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})" '
        f'fill="none" stroke="{color}" stroke-width="{sw:.2f}" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICON_SHAPES[name]}</g>'
    )


def _human_svg(cx: float, cy: float, scale: float = 1.0) -> str:
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})">'
        f'<circle cx="0" cy="0" r="30" fill="#EDF2F6" stroke="#B4C5D2" stroke-width="1.5"/>'
        f'<circle cx="0" cy="-9" r="9.5" fill="#FFFFFF" stroke="#2F4A5E" stroke-width="1.9"/>'
        f'<path d="M-17 18 C-17 6, -9 2, 0 2 C9 2, 17 6, 17 18" fill="#FFFFFF" stroke="#2F4A5E" stroke-width="1.9" stroke-linecap="round"/>'
        f'</g>'
    )


def _robot_svg(cx: float, cy: float, scale: float = 1.0, speaking_id: str = "") -> str:
    mouth = (
        f'<rect id="{speaking_id}" x="-5.5" y="4" width="11" height="4.2" rx="2.1" fill="#4A6B82"/>'
        if speaking_id
        else '<path d="M-5.5 5.5 Q0 9.5 5.5 5.5" fill="none" stroke="#2F4A5E" stroke-width="1.7" stroke-linecap="round"/>'
    )
    return (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})">'
        f'<circle cx="0" cy="0" r="30" fill="#EDF2F6" stroke="#4A6B82" stroke-width="1.5"/>'
        f'<line x1="0" y1="-14" x2="0" y2="-21" stroke="#2F4A5E" stroke-width="1.9" stroke-linecap="round"/>'
        f'<circle cx="0" cy="-23" r="2.6" fill="#4A6B82" stroke="#2F4A5E" stroke-width="1.2"/>'
        f'<rect x="-20" y="-6" width="3.8" height="9" rx="1.9" fill="#C5D0D8" stroke="#2F4A5E" stroke-width="1.3"/>'
        f'<rect x="16.2" y="-6" width="3.8" height="9" rx="1.9" fill="#C5D0D8" stroke="#2F4A5E" stroke-width="1.3"/>'
        f'<rect x="-16" y="-14" width="32" height="27" rx="7.5" fill="#4A6B82" stroke="#2F4A5E" stroke-width="1.7"/>'
        f'<rect x="-11.5" y="-9" width="23" height="10.5" rx="4" fill="#FFFFFF"/>'
        f'<circle cx="-5" cy="-3.8" r="2.2" fill="#2F4A5E"/>'
        f'<circle cx="5" cy="-3.8" r="2.2" fill="#2F4A5E"/>'
        f'<rect x="-8" y="2.5" width="16" height="7" rx="2.8" fill="#FFFFFF" opacity="0.92"/>'
        f'{mouth}'
        f'</g>'
    )


# ----------------------------------------------------------------------
# Single General-Audience 2x Retina Animation (960x410 -> 1920x820, 16s)
# ----------------------------------------------------------------------


def build_general_audience_html() -> str:
    font_css = load_latin_modern_css()
    img_sweep = _data_uri(FRAME_SWEEP, max_dim=800)
    img_stop = _data_uri(FRAME_STOP, max_dim=800)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<style>
{font_css}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 960px; height: 410px; overflow: hidden; background: #FFFFFF;
  font-family: "Latin Modern Roman", "STIX Two Text", "Times New Roman", Georgia, serif;
  color: #1E2B38;
  -webkit-font-smoothing: antialiased;
}}
svg {{ display: block; width: 960px; height: 410px; }}
</style>
</head>
<body>
<svg id="scene" xmlns="http://www.w3.org/2000/svg" width="960" height="410" viewBox="0 0 960 410">
  <defs>
    <marker id="a-gray" viewBox="0 0 10 10" refX="8.4" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse"><path d="M1 1.5 L8.8 5 L1 8.5 L2.8 5 Z" fill="#8896A4"/></marker>
    <marker id="a-steel" viewBox="0 0 10 10" refX="8.4" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M1 1.5 L8.8 5 L1 8.5 L2.8 5 Z" fill="#4A6B82"/></marker>
    <marker id="a-terra" viewBox="0 0 10 10" refX="8.4" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M1 1.5 L8.8 5 L1 8.5 L2.8 5 Z" fill="#B85D43"/></marker>
    <clipPath id="ph-scr"><rect x="312" y="138" width="98" height="164" rx="10"/></clipPath>
    <clipPath id="ph3-scr"><rect x="546" y="138" width="98" height="164" rx="10"/></clipPath>
    <filter id="pill-sh" x="-10%" y="-10%" width="125%" height="135%">
      <feDropShadow dx="1.2" dy="1.2" stdDeviation="0" flood-color="#1E2B38" flood-opacity="0.18"/>
    </filter>
  </defs>

  <rect width="960" height="410" fill="#FFFFFF"/>

  <!-- ================= TOP 4-STEP PROGRESS STRIP (Clean, Plain Language) ================= -->
  <g id="steps">
    <g id="st-0">
      <rect class="st-bg" x="18" y="14" width="218" height="40" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.2"/>
      <text class="st-lbl" x="127" y="39" font-size="14" font-weight="700" fill="#4A5A6A" text-anchor="middle">1. Ask</text>
    </g>
    <g id="st-1">
      <rect class="st-bg" x="252" y="14" width="218" height="40" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.2"/>
      <text class="st-lbl" x="361" y="39" font-size="14" font-weight="700" fill="#4A5A6A" text-anchor="middle">2. Sweep &amp; Feel</text>
    </g>
    <g id="st-2">
      <rect class="st-bg" x="486" y="14" width="218" height="40" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.2"/>
      <text class="st-lbl" x="595" y="39" font-size="14" font-weight="700" fill="#4A5A6A" text-anchor="middle">3. Center &amp; Read</text>
    </g>
    <g id="st-3">
      <rect class="st-bg" x="720" y="14" width="222" height="40" rx="8" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.2"/>
      <text class="st-lbl" x="831" y="39" font-size="14" font-weight="700" fill="#4A5A6A" text-anchor="middle">4. Hear Answer</text>
    </g>
  </g>
  <line x1="18" y1="64" x2="942" y2="64" stroke="#E2E8F0" stroke-width="2" stroke-linecap="round"/>
  <line id="prog-bar" x1="18" y1="64" x2="18" y2="64" stroke="#4A6B82" stroke-width="2.6" stroke-linecap="round"/>

  <!-- ================= 4 CLEAN STEP CARDS (y = 78..392) ================= -->

  <!-- CARD 1: Human & Robot Conversation -->
  <rect id="c0" x="18" y="78" width="218" height="314" rx="12" fill="#FFFFFF" stroke="#C5D0D8" stroke-width="1.3"/>
  <!-- Human top-left -->
  <circle id="h-ring" cx="62" cy="134" r="30" fill="none" stroke="#4A6B82" stroke-width="1.6" opacity="0"/>
  {_human_svg(62, 134, 0.90)}
  <rect id="h-bub" x="100" y="106" width="124" height="56" rx="10" fill="#EDF2F6" stroke="#B4C5D2" stroke-width="1.2"/>
  <text x="162" y="131" font-size="13.5" font-weight="700" fill="#1E2B38" text-anchor="middle">“Find a</text>
  <text x="162" y="149" font-size="13.5" font-weight="700" fill="#1E2B38" text-anchor="middle">restaurant”</text>

  <!-- Conversational arrow down -->
  <path id="c0-arrow" d="M 127 174 L 127 216" fill="none" stroke="#B4C5D2" stroke-width="1.7" marker-end="url(#a-gray)"/>

  <!-- Robot reply bottom-right -->
  <circle id="r1-ring" cx="192" cy="272" r="30" fill="none" stroke="#4A6B82" stroke-width="1.6" opacity="0"/>
  {_robot_svg(192, 272, 0.90, "r1-mouth")}
  <rect id="r1-bub" x="30" y="232" width="122" height="78" rx="10" fill="#4A6B82" stroke="#2F4A5E" stroke-width="1.3" opacity="0.28"/>
  <circle cx="52" cy="256" r="10" fill="#FFFFFF"/>
  {_icon_svg("check", 52, 256, "#2F4A5E", 0.52, 2.2)}
  <text x="68" y="261" font-size="14" font-weight="700" fill="#FFFFFF">Restaurant</text>
  <text x="91" y="286" font-size="11.5" font-style="italic" fill="#DCE6EE" text-anchor="middle">Confirmed ✓</text>

  <!-- Subtle offline tag at bottom of card 1 -->
  <rect x="74" y="352" width="106" height="24" rx="12" fill="#F8FAFC" stroke="#C5D0D8" stroke-width="1.1"/>
  {_icon_svg("wifi_off", 94, 364, "#4A6B82", 0.52, 1.8)}
  <text x="136" y="368" font-size="11.5" font-weight="700" fill="#2F4A5E" text-anchor="middle">On-Device</text>

  <!-- CARD 2: Phone Sweeping + Guiding Ramp -->
  <rect id="c1" x="252" y="78" width="218" height="314" rx="12" fill="#FFFFFF" stroke="#C5D0D8" stroke-width="1.3"/>
  <!-- Arched Sweep Loop (left -> right only, matching camera pan) -->
  <path id="sweep-arc" d="M 307 118 Q 361 94 415 118" fill="none" stroke="#4A6B82" stroke-width="1.7" marker-end="url(#a-steel)"/>
  <circle id="sweep-dot" cx="361" cy="106" r="4.5" fill="#4A6B82" stroke="#FFFFFF" stroke-width="1.2"/>
  <text x="361" y="96" font-size="11.5" font-weight="700" fill="#4A6B82" text-anchor="middle">Sweep</text>

  <!-- Flanking steel-blue haptic ripples -->
  <g id="s2-r1" opacity="0.25">
    <path d="M 298 200 Q 290 220 298 240" fill="none" stroke="#4A6B82" stroke-width="1.7" stroke-linecap="round"/>
    <path d="M 424 200 Q 432 220 424 240" fill="none" stroke="#4A6B82" stroke-width="1.7" stroke-linecap="round"/>
  </g>
  <g id="s2-r2" opacity="0.14">
    <path d="M 289 188 Q 279 220 289 252" fill="none" stroke="#4A6B82" stroke-width="1.5" stroke-linecap="round"/>
    <path d="M 433 188 Q 443 220 433 252" fill="none" stroke="#4A6B82" stroke-width="1.5" stroke-linecap="round"/>
  </g>
  <g id="s2-r3" opacity="0.08">
    <path d="M 280 176 Q 268 220 280 264" fill="none" stroke="#4A6B82" stroke-width="1.3" stroke-linecap="round"/>
    <path d="M 442 176 Q 454 220 442 264" fill="none" stroke="#4A6B82" stroke-width="1.3" stroke-linecap="round"/>
  </g>

  <!-- Sweeping phone with real YKF airport view -->
  <rect x="307" y="133" width="108" height="174" rx="14" fill="#2F4A5E" stroke="#1E2B38" stroke-width="1.3"/>
  <g clip-path="url(#ph-scr)">
    <image id="s2-img" href="{img_sweep}" x="309" y="124" width="122" height="216" preserveAspectRatio="none"/>
    <rect id="s2-bbox" x="361" y="182" width="60" height="12" rx="2.5" fill="none" stroke="#8EC0DB" stroke-width="2.1"/>
    <path d="M 343 180 V172 H351 M 371 172 H379 V180 M 343 204 V212 H351 M 371 212 H379 V204" fill="none" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/>
  </g>
  <rect x="345" y="142" width="32" height="6.5" rx="3.2" fill="#0B1120"/>

  <!-- Live Guiding Haptic Ramp & 3 pass indicators below phone -->
  <rect x="272" y="318" width="178" height="58" rx="9" fill="#EDF2F6" stroke="#B4C5D2" stroke-width="1.2"/>
  <text id="s2-lbl" x="279" y="336" font-size="11.2" font-weight="700" fill="#2F4A5E">Guiding buzz</text>
  <!-- 3 pass indicator squares (Reading-the-Loop motif) -->
  <rect id="p-led0" x="400" y="325.5" width="11" height="11" rx="2.3" fill="#FFFFFF" stroke="#4A6B82" stroke-width="1.2"/>
  <rect id="p-led1" x="415" y="325.5" width="11" height="11" rx="2.3" fill="#FFFFFF" stroke="#4A6B82" stroke-width="1.2"/>
  <rect id="p-led2" x="430" y="325.5" width="11" height="11" rx="2.3" fill="#FFFFFF" stroke="#4A6B82" stroke-width="1.2"/>
  <!-- Live smooth wave -->
  <path id="s2-wave" d="M 284 358 L 438 358" fill="none" stroke="#4A6B82" stroke-width="2.1" stroke-linecap="round"/>

  <!-- CARD 3: Center & Reading on Phone -->
  <rect id="c2" x="486" y="78" width="218" height="314" rx="12" fill="#FFFFFF" stroke="#C5D0D8" stroke-width="1.3"/>
  <rect id="s3-hold" x="555" y="96" width="80" height="22" rx="11" fill="#F8ECE8" stroke="#D9A596" stroke-width="1.2"/>
  <text x="595" y="111" font-size="11.5" font-weight="700" fill="#B85D43" text-anchor="middle">2 s Hold</text>

  <!-- Terracotta strong haptic ripples -->
  <g id="s3-rips" opacity="0.30">
    <path d="M 531 194 Q 522 220 531 246" fill="none" stroke="#B85D43" stroke-width="2.1" stroke-linecap="round"/>
    <path d="M 659 194 Q 668 220 659 246" fill="none" stroke="#B85D43" stroke-width="2.1" stroke-linecap="round"/>
    <path d="M 521 182 Q 510 220 521 258" fill="none" stroke="#B85D43" stroke-width="1.7" stroke-linecap="round" opacity="0.78"/>
    <path d="M 669 182 Q 680 220 669 258" fill="none" stroke="#B85D43" stroke-width="1.7" stroke-linecap="round" opacity="0.78"/>
    <path d="M 512 170 Q 500 220 512 270" fill="none" stroke="#B85D43" stroke-width="1.3" stroke-linecap="round" opacity="0.48"/>
    <path d="M 678 170 Q 690 220 678 270" fill="none" stroke="#B85D43" stroke-width="1.3" stroke-linecap="round" opacity="0.48"/>
  </g>

  <!-- Locked phone showing real centered sign -->
  <rect x="541" y="133" width="108" height="174" rx="14" fill="#2F4A5E" stroke="#1E2B38" stroke-width="1.3"/>
  <g clip-path="url(#ph3-scr)">
    <image href="{img_stop}" x="527" y="134" width="140" height="248" preserveAspectRatio="none"/>
    <rect x="561" y="207" width="68" height="12" rx="2.5" fill="none" stroke="#E89A7E" stroke-width="2.0"/>
    <path d="M 556 205 V197 H564 M 626 197 H634 V205 M 556 221 V229 H564 M 626 229 H634 V221" fill="none" stroke="#B85D43" stroke-width="2.0" stroke-linecap="round"/>
  </g>
  <rect x="579" y="142" width="32" height="6.5" rx="3.2" fill="#0B1120"/>

  <!-- High pulse wave + 2/2 verified pills below phone -->
  <rect x="506" y="318" width="178" height="58" rx="9" fill="#F8ECE8" stroke="#D9A596" stroke-width="1.2"/>
  <path id="s3-wave" d="M 516 336 L 674 336" fill="none" stroke="#B85D43" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>
  <g id="s3-p1" opacity="0.25">
    <rect x="516" y="348" width="74" height="21" rx="10.5" fill="#FFFFFF" stroke="#4A6B82" stroke-width="1.1"/>
    <text x="553" y="362" font-size="11.5" font-weight="700" fill="#2F4A5E" text-anchor="middle">← Left ✓</text>
  </g>
  <g id="s3-p2" opacity="0.25">
    <rect x="598" y="348" width="76" height="21" rx="10.5" fill="#FFFFFF" stroke="#4A6B82" stroke-width="1.1"/>
    <text x="636" y="362" font-size="11.5" font-weight="700" fill="#2F4A5E" text-anchor="middle">&lt; 5 m ✓</text>
  </g>

  <!-- CARD 4: Spoken Feedback from Robot -->
  <rect id="c3" x="720" y="78" width="222" height="314" rx="12" fill="#FFFFFF" stroke="#C5D0D8" stroke-width="1.3"/>
  <!-- Robot centered upper half with pulsing speaker rings -->
  <circle id="r2-arc1" cx="831" cy="146" r="32" fill="none" stroke="#B85D43" stroke-width="1.6" opacity="0"/>
  <circle id="r2-arc2" cx="831" cy="146" r="40" fill="none" stroke="#B85D43" stroke-width="1.2" opacity="0"/>
  {_robot_svg(831, 146, 1.08, "r2-mouth")}
  <rect id="s4-hoff" x="783" y="192" width="96" height="21" rx="10.5" fill="#F8FAFC" stroke="#C5D0D8" stroke-width="1.1" opacity="0.35"/>
  <text x="831" y="206" font-size="11" font-weight="700" fill="#4A5A6A" text-anchor="middle">Haptics off</text>

  <!-- Large, crystal-clear spoken guidance card -->
  <rect id="s4-qbox" x="736" y="232" width="190" height="142" rx="10" fill="#F8ECE8" stroke="#D9A596" stroke-width="1.4"/>
  <circle cx="831" cy="256" r="14" fill="#FFFFFF" stroke="#D9A596" stroke-width="1.1"/>
  {_icon_svg("speaker", 831, 256, "#B85D43", 0.68, 1.8)}
  <text id="q1" x="831" y="294" font-size="13.5" font-weight="700" fill="#1E2B38" text-anchor="middle" opacity="0.25">“Restaurant sign is</text>
  <text id="q2" x="831" y="314" font-size="13.5" font-weight="700" fill="#1E2B38" text-anchor="middle" opacity="0.25">less than 5 meters</text>
  <text id="q3" x="831" y="334" font-size="13.5" font-weight="700" fill="#1E2B38" text-anchor="middle" opacity="0.25">away. Follow the</text>
  <text id="q4" x="831" y="354" font-size="13.5" font-weight="700" fill="#1E2B38" text-anchor="middle" opacity="0.25">arrow to the left.”</text>

  <!-- ================= GENTLE MARCHING INTER-STAGE ARROWS ================= -->
  <path id="w01" d="M 237 235 L 249 235" fill="none" stroke="#94A3B8" stroke-width="2.0" stroke-dasharray="4 3" marker-end="url(#a-gray)"/>
  <path id="w12" d="M 471 235 L 483 235" fill="none" stroke="#94A3B8" stroke-width="2.0" stroke-dasharray="4 3" marker-end="url(#a-gray)"/>
  <path id="w23" d="M 705 235 L 717 235" fill="none" stroke="#94A3B8" stroke-width="2.0" stroke-dasharray="4 3" marker-end="url(#a-gray)"/>
</svg>

<script>
const clamp = (x, a=0, b=1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const ease = t => t < 0.5 ? 2*t*t : 1 - Math.pow(-2*t + 2, 2) / 2;
const win = (t, a, b, f=0.30) => Math.min(seg(t, a, a + f), 1 - seg(t, b - f, b));
const $ = id => document.getElementById(id);

function setTopSteps(stage, t) {{
  const pal = [
    {{ bg: '#EDF2F6', stroke: '#4A6B82', ink: '#1E2B38' }},
    {{ bg: '#EDF2F6', stroke: '#4A6B82', ink: '#1E2B38' }},
    {{ bg: '#F8ECE8', stroke: '#B85D43', ink: '#8F3F29' }},
    {{ bg: '#F8ECE8', stroke: '#B85D43', ink: '#8F3F29' }},
  ];
  for (let i = 0; i < 4; i++) {{
    const g = $('st-' + i);
    const bg = g.querySelector('.st-bg');
    const lbl = g.querySelector('.st-lbl');
    const card = $('c' + i);
    if (i === stage) {{
      bg.setAttribute('fill', pal[i].bg);
      bg.setAttribute('stroke', pal[i].stroke);
      bg.setAttribute('stroke-width', '2.0');
      lbl.setAttribute('fill', pal[i].ink);
      card.setAttribute('stroke', pal[i].stroke);
      card.setAttribute('stroke-width', '2.1');
    }} else if (i < stage) {{
      bg.setAttribute('fill', '#FFFFFF');
      bg.setAttribute('stroke', '#94A3B8');
      bg.setAttribute('stroke-width', '1.2');
      lbl.setAttribute('fill', '#334155');
      card.setAttribute('stroke', '#C5D0D8');
      card.setAttribute('stroke-width', '1.3');
    }} else {{
      bg.setAttribute('fill', '#F8FAFC');
      bg.setAttribute('stroke', '#CBD5E1');
      bg.setAttribute('stroke-width', '1.1');
      lbl.setAttribute('fill', '#64748B');
      card.setAttribute('stroke', '#C5D0D8');
      card.setAttribute('stroke-width', '1.3');
    }}
  }}
  const p = clamp(t / 17.2, 0, 1);
  $('prog-bar').setAttribute('x2', (18 + 924 * p).toFixed(1));
  $('prog-bar').setAttribute('stroke', pal[stage].stroke);
}}

function setConnector(id, active, color, marker, t) {{
  const el = $(id);
  el.setAttribute('stroke', active ? color : '#B4C5D2');
  el.setAttribute('stroke-width', active ? '2.2' : '1.6');
  el.setAttribute('stroke-dashoffset', (-t * (active ? 18 : 6)).toFixed(1));
  el.setAttribute('marker-end', `url(#${{active ? marker : 'a-gray'}})`);
}}

function drawWave2(active, strength, t) {{
  const el = $('s2-wave');
  const x0 = 284, x1 = 438, cy = 358;
  if (!active) {{
    el.setAttribute('d', `M ${{x0}} ${{cy}} L ${{x1}} ${{cy}}`);
    el.setAttribute('stroke', '#94A3B8');
    el.setAttribute('stroke-dasharray', '4 4');
    return;
  }}
  el.removeAttribute('stroke-dasharray');
  el.setAttribute('stroke', '#4A6B82');
  const amp = 3 + strength * 10;
  const pts = [];
  for (let i = 0; i <= 56; i++) {{
    const u = i / 56;
    const x = x0 + (x1 - x0) * u;
    const env = Math.sin(Math.PI * u);
    const y = cy + Math.sin(u * Math.PI * 8 - t * 6.0) * amp * (0.35 + 0.65 * env);
    pts.push((i === 0 ? 'M' : 'L') + x.toFixed(1) + ' ' + y.toFixed(1));
  }}
  el.setAttribute('d', pts.join(' '));
}}

function drawWave3(active, t) {{
  const el = $('s3-wave');
  const x0 = 516, x1 = 674, cy = 335;
  if (!active) {{
    el.setAttribute('d', `M ${{x0}} ${{cy}} L ${{x1}} ${{cy}}`);
    el.setAttribute('stroke', '#D9A596');
    el.setAttribute('stroke-dasharray', '4 4');
    return;
  }}
  el.removeAttribute('stroke-dasharray');
  el.setAttribute('stroke', '#B85D43');
  const pts = [];
  for (let i = 0; i <= 60; i++) {{
    const u = i / 60;
    const x = x0 + (x1 - x0) * u;
    const ph = ((u * 6 - t * 1.6) % 1 + 1) % 1;
    const tri = ph < 0.25 ? ph * 4 : (ph < 0.75 ? 2 - ph * 4 : ph * 4 - 4);
    const y = cy + tri * 9.5;
    pts.push((i === 0 ? 'M' : 'L') + x.toFixed(1) + ' ' + y.toFixed(1));
  }}
  el.setAttribute('d', pts.join(' '));
}}

window.renderAt = function(t) {{
  // Calm 16.0 s loop: 4.0 s per step
  const stage = t < 4.0 ? 0 : (t < 8.0 ? 1 : (t < 12.0 ? 2 : 3));
  setTopSteps(stage, t);

  setConnector('w01', t >= 3.2 && t < 4.6, '#4A6B82', 'a-steel', t);
  setConnector('w12', t >= 7.2 && t < 8.6, '#B85D43', 'a-terra', t);
  setConnector('w23', t >= 11.2 && t < 12.6, '#B85D43', 'a-terra', t);

  // ---- Step 1: Human & Robot Conversation (0.0 - 4.0 s) ----
  const hOn = win(t, 0.2, 2.2, 0.3);
  const hp = (t * 0.9) % 1;
  $('h-ring').setAttribute('r', (30 + hp * 10).toFixed(1));
  $('h-ring').setAttribute('opacity', (hOn * (1 - hp) * 0.65).toFixed(2));
  $('c0-arrow').setAttribute('stroke', t >= 1.5 && t < 3.6 ? '#4A6B82' : '#B4C5D2');
  $('c0-arrow').setAttribute('marker-end', t >= 1.5 && t < 3.6 ? 'url(#a-steel)' : 'url(#a-gray)');
  $('r1-bub').setAttribute('opacity', (t >= 2.0 ? 1 : 0.26).toString());
  const r1On = win(t, 2.0, 3.8, 0.3);
  const r1p = (t * 1.0) % 1;
  $('r1-ring').setAttribute('r', (30 + r1p * 10).toFixed(1));
  $('r1-ring').setAttribute('opacity', (r1On * (1 - r1p) * 0.65).toFixed(2));
  $('r1-mouth').setAttribute('fill', r1On > 0.2 ? '#B85D43' : '#4A6B82');

  // ---- Step 2: Phone Sweeping Left -> Right + Guiding Haptics (4.0 - 8.0 s) ----
  const s2Prog = ease(seg(t, 4.0, 7.8));
  const pan = stage === 1 ? s2Prog : (stage > 1 ? 1 : 0);
  const dx = pan * 17;
  $('s2-img').setAttribute('x', (309 - dx).toFixed(1));
  $('s2-bbox').setAttribute('x', (361 - dx).toFixed(1));
  const su = stage === 0 ? 0.06 : (stage === 1 ? 0.06 + 0.88 * s2Prog : 0.94);
  const sx = (1-su)*(1-su)*307 + 2*(1-su)*su*361 + su*su*415;
  const sy = (1-su)*(1-su)*118 + 2*(1-su)*su*94 + su*su*118;
  $('sweep-dot').setAttribute('cx', sx.toFixed(1));
  $('sweep-dot').setAttribute('cy', sy.toFixed(1));

  const s2Pulse = 0.5 + 0.5 * Math.sin(t * 4.5);
  $('s2-r1').setAttribute('opacity', (stage === 1 ? 0.55 + 0.35 * s2Pulse : 0.22).toFixed(2));
  $('s2-r2').setAttribute('opacity', (stage === 1 && s2Prog > 0.32 ? 0.45 + 0.35 * s2Pulse : 0.14).toFixed(2));
  $('s2-r3').setAttribute('opacity', (stage === 1 && s2Prog > 0.65 ? 0.40 + 0.35 * s2Pulse : 0.08).toFixed(2));

  const leds = t < 4.0 ? 0 : (t < 5.3 ? 1 : (t < 6.6 ? 2 : 3));
  for (let i = 0; i < 3; i++) {{
    $('p-led' + i).setAttribute('fill', i < leds ? '#4A6B82' : '#FFFFFF');
  }}
  $('s2-lbl').textContent = stage === 1
    ? (s2Prog < 0.35 ? 'Guiding · Low' : (s2Prog < 0.72 ? 'Guiding · Med' : 'Guiding · Strong'))
    : 'Guiding buzz';
  drawWave2(stage === 1, s2Prog, t);

  // ---- Step 3: Center & Reading on Phone (8.0 - 12.0 s) ----
  const c3Pulse = 0.5 + 0.5 * Math.sin(t * 5.8);
  $('s3-rips').setAttribute('opacity', (stage === 2 ? 0.60 + 0.38 * c3Pulse : 0.25).toFixed(2));
  $('s3-hold').setAttribute('stroke', stage === 2 ? '#B85D43' : '#D9A596');
  drawWave3(stage === 2, t);
  $('s3-p1').setAttribute('opacity', (t >= 9.1 ? 1 : 0.25).toString());
  $('s3-p2').setAttribute('opacity', (t >= 10.3 ? 1 : 0.25).toString());

  // ---- Step 4: Spoken Feedback from Robot (12.0 - 17.6 s, slower cadence) ----
  const r2On = win(t, 12.1, 16.0, 0.35);
  const a1 = (t * 0.75) % 1;
  $('r2-arc1').setAttribute('r', (32 + a1 * 14).toFixed(1));
  $('r2-arc1').setAttribute('opacity', (r2On * (1 - a1) * 0.75).toFixed(2));
  const a2 = ((t * 0.75) + 0.5) % 1;
  $('r2-arc2').setAttribute('r', (32 + a2 * 18).toFixed(1));
  $('r2-arc2').setAttribute('opacity', (r2On * (1 - a2) * 0.45).toFixed(2));
  $('r2-mouth').setAttribute('fill', r2On > 0.15 ? '#B85D43' : '#4A6B82');
  $('s4-hoff').setAttribute('opacity', (t >= 12.0 ? 1 : 0.35).toString());

  $('q1').setAttribute('opacity', (0.22 + 0.78 * ease(seg(t, 12.3, 12.75))).toFixed(2));
  $('q2').setAttribute('opacity', (0.22 + 0.78 * ease(seg(t, 13.25, 13.70))).toFixed(2));
  $('q3').setAttribute('opacity', (0.22 + 0.78 * ease(seg(t, 14.20, 14.65))).toFixed(2));
  $('q4').setAttribute('opacity', (0.22 + 0.78 * ease(seg(t, 15.15, 15.60))).toFixed(2));
}};

window.renderAt(0);
</script>
</body>
</html>
"""


# ----------------------------------------------------------------------
# Single-instance headless Chrome CDP renderer -> two-pass ffmpeg GIF
# ----------------------------------------------------------------------


def _start_chrome_cdp(profile_dir: Path) -> tuple[subprocess.Popen, str]:
    if not CHROME_BIN.exists():
        raise FileNotFoundError(f"Google Chrome not found at {CHROME_BIN}")
    env = dict(os.environ)
    env["HOME"] = str(profile_dir)
    proc = subprocess.Popen(
        [
            str(CHROME_BIN),
            "--headless=new",
            "--disable-gpu",
            "--disable-crash-reporter",
            "--hide-scrollbars",
            "--remote-debugging-port=0",
            "--no-first-run",
            "--no-default-browser-check",
            f"--user-data-dir={profile_dir}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )
    port_file = profile_dir / "DevToolsActivePort"
    deadline = time.time() + 15.0
    port = None
    while time.time() < deadline:
        if port_file.exists():
            lines = port_file.read_text(encoding="utf-8").splitlines()
            if lines and lines[0].strip().isdigit():
                port = int(lines[0].strip())
                break
        if proc.poll() is not None:
            err = proc.stderr.read() if proc.stderr else ""
            raise RuntimeError(f"Chrome exited early (rc={proc.returncode}): {err}")
        time.sleep(0.05)
    if port is None:
        proc.terminate()
        raise TimeoutError("Timed out waiting for Chrome DevToolsActivePort")

    ws_url = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=2.0) as resp:
                targets = json.loads(resp.read().decode("utf-8"))
            page = next((x for x in targets if x.get("type") == "page" and "webSocketDebuggerUrl" in x), None)
            if page:
                ws_url = page["webSocketDebuggerUrl"]
                break
        except Exception:
            time.sleep(0.05)
    if not ws_url:
        proc.terminate()
        raise RuntimeError("Could not locate Chrome page CDP WebSocket target")
    return proc, ws_url


def render_html_to_gif(
    html_content: str,
    width: int,
    height: int,
    duration: float,
    fps: int,
    out_gif: Path,
    scale: float = 2.0,
) -> Path:
    n_frames = int(round(duration * fps))
    tmp_root = Path(tempfile.mkdtemp(prefix="see2hear_anim_"))
    profile_dir = tmp_root / "chrome_profile"
    frames_dir = tmp_root / "frames"
    profile_dir.mkdir(parents=True)
    frames_dir.mkdir(parents=True)
    html_path = tmp_root / "anim.html"
    html_path.write_text(html_content, encoding="utf-8")

    proc = None
    cdp = None
    try:
        proc, ws_url = _start_chrome_cdp(profile_dir)
        cdp = _CDPClient(ws_url)
        cdp.call("Page.enable")
        cdp.call(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": scale,
                "mobile": False,
            },
        )
        cdp.call("Page.navigate", {"url": html_path.as_uri()})
        cdp.call(
            "Runtime.evaluate",
            {
                "expression": (
                    "new Promise(resolve => {"
                    "  const done = () => document.fonts.ready.then(() => setTimeout(() => resolve('ok'), 80));"
                    "  if (document.readyState === 'complete') done();"
                    "  else window.addEventListener('load', done, {once: true});"
                    "})"
                ),
                "awaitPromise": True,
            },
        )
        for i in range(n_frames):
            t = i / fps
            cdp.call("Runtime.evaluate", {"expression": f"window.renderAt({t:.5f})"})
            shot = cdp.call("Page.captureScreenshot", {"format": "png"})
            (frames_dir / f"frame_{i:04d}.png").write_bytes(base64.b64decode(shot["data"]))
    finally:
        if cdp is not None:
            cdp.close()
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()

    out_gif.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(fps),
        "-i",
        str(frames_dir / "frame_%04d.png"),
        "-vf",
        "split[s0][s1];[s0]palettegen=max_colors=256:reserve_transparent=1:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle",
        str(out_gif),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    shutil.rmtree(tmp_root, ignore_errors=True)
    if res.returncode != 0 or not out_gif.exists():
        raise RuntimeError(f"ffmpeg failed for {out_gif.name}: {res.stderr.strip()}")
    return out_gif


def extract_live_demo_poster() -> Path:
    src = GIF_OUT / "live_demo.gif"
    dst = PNG_OUT / "live_demo_poster.png"
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-ss",
        "2.2",
        "-i",
        str(src),
        "-frames:v",
        "1",
        str(dst),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0 or not dst.exists():
        raise RuntimeError(f"Failed to extract live_demo_poster.png: {res.stderr.strip()}")
    return dst


def main() -> None:
    t0 = time.time()
    p1 = render_html_to_gif(
        build_general_audience_html(),
        width=960,
        height=410,
        duration=17.6,
        fps=15,
        out_gif=GIF_OUT / "system_pipeline.gif",
        scale=2.0,
    )
    print(f"Built {p1.relative_to(REPO_ROOT)} ({p1.stat().st_size / 1024:.1f} KB)")

    poster = extract_live_demo_poster()
    print(f"Built {poster.relative_to(REPO_ROOT)} ({poster.stat().st_size / 1024:.1f} KB)")
    print(f"Done in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
