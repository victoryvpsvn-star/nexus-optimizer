#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SAKURA TOOL — NEXUS OPTIMIZER (CMD edition) v5.0.0 "UPDATE BÁ"
=============================================================
Đa-tool tối ưu hệ thống chạy bằng dòng lệnh, chủ đề Sakura hồng, bo góc mềm.

Danh mục (1-9):
  1. Tổng quan   — Dashboard theo dõi CPU / RAM / Disk
  2. Dọn dẹp     — Dọn Disk + RAM CÙNG LÚC
  3. Gaming Mode — Bộ tối ưu chơi game (power plan, Game DVR, HAGS, network...)
  4. Tinh chỉnh  — System tweaks (telemetry, quảng cáo, hiển thị...)
  5. App Optimizer — Khởi động, cache app, DNS, ưu tiên tiến trình
  6. Fixes       — Sửa lỗi: SCREENSHOT, mạng, Windows Update, Store, SFC/DISM...
  7. Dịch vụ     — Quản lý Windows Services + preset gaming
  8. Tiến trình  — Xem / kill / đổi ưu tiên process
  9. Backup && Restore — Tạo backup / Dùng backup (mục cuối)
  0. Settings    — Ngôn ngữ, theme, XUẤT CONFIG, nhập config, replay intro,
                   CHANGELOG, kiểm tra update
  R. Revert nhanh toàn bộ tweak đã áp dụng
  Q. Thoát

★ PHÍM ĐẶC BIỆT (v5.0.0 UPDATE BÁ) ★
  A. AUTO-OPTIMIZE — 1 phím: RAM + dọn an toàn + toàn bộ tweak mức thấp
  B. BENCHMARK     — SAKURA SCORE 0-1000 (CPU/RAM/Disk) + rank + lịch sử
  N. NETWORK TEST  — đo ping 6 máy chủ, gợi ý DNS nhanh nhất
  M. LIVE MONITOR  — dashboard real-time + mascot Sakura
  P. EXPORT REPORT — báo cáo hệ thống đầy đủ ra file .txt

Đặc điểm:
- Người dùng MỚI (xác định theo UUID của máy): hỏi ngôn ngữ Anh/Việt,
  intro hướng dẫn từng bước, tóm tắt cảnh báo. Lưu vào profile JSON.
- Người dùng CŨ: vào thẳng menu, hiện số lần đã dùng + điểm benchmark.
- Mọi tác động nguy hiểm đều có CẢNH BÁO + xác nhận (việc nguy hiểm cao nhất
  yêu cầu gõ YES).
- Mascot Sakura phản ứng theo tải máy (mặt + câu nói).
- Trên Linux / môi trường không phải Windows: tool chạy SIM (dry-run),
  chỉ in lệnh sẽ chạy thay vì thực thi — dùng để xem trước an toàn.

Chạy:
    python sakura_cmd.py
    python sakura_cmd.py --lang vi          # ép ngôn ngữ
    python sakura_cmd.py --dry-run          # chỉ mô phỏng, không đổi gì
    python sakura_cmd.py --selftest         # tự kiểm tra toàn bộ module
    python sakura_cmd.py --reset-profile    # quay về trạng thái "người mới"
    python sakura_cmd.py --action auto      # chạy 1 việc rồi thoát:
    #        auto | bench | ping | report | monitor | clean | info
    python sakura_cmd.py --action clean --yes   # không hỏi xác nhận (cẩn thận)

Chơi kèm intro animation:
    python nexus_intro.py --run sakura_cmd.py
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import platform
import random
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import zipfile
from datetime import datetime

try:
    import psutil  # optional — có thì dashboard / tiến trình đẹp hơn
except Exception:
    psutil = None

VERSION  = "5.0.0"
APP      = "SAKURA TOOL"
SUBTITLE = "NEXUS OPTIMIZER"
IS_WIN   = (os.name == "nt")
ESC      = "\x1b["

# ------------------------------------------------------------------ #
# Trạng thái toàn cục
# ------------------------------------------------------------------ #
LANG     = "vi"      # "vi" | "en"
DRY_RUN  = True      # True = chỉ mô phỏng (mặc định bật khi không phải Windows)
NOCOLOR  = False
ASCII_UI = False
EOF_HIT  = False
ARGS     = None
CMD_LOG  = []        # log các lệnh đã áp dụng (đưa vào backup manifest)
PROFILE  = {}

THEMES = {                       # accent màu chủ đề (RGB)
    "sakura":   (255, 126, 182),  # hồng sakura chuẩn
    "rose":     (255, 168, 150),  # hồng đào / rose gold
    "lavender": (205, 155, 255),  # tím oải hương
    "sky":      (150, 205, 255),  # xanh bầu dục nhạt
}
ACCENT = THEMES["sakura"]


class MenuQuit(Exception):
    """Người dùng Ctrl+C / hết stream input -> thoát gracefully."""
    pass


# ------------------------------------------------------------------ #
# Console setup (Windows: bật UTF-8 + ANSI VT)
# ------------------------------------------------------------------ #
def setup_console():
    ok = True
    if IS_WIN:
        try:
            k32 = ctypes.windll.kernel32
            k32.SetConsoleOutputCP(65001)
            handle = k32.GetStdHandle(-11)
            mode = ctypes.c_uint32()
            if k32.GetConsoleMode(handle, ctypes.byref(mode)):
                ok = bool(k32.SetConsoleMode(handle, mode.value | 0x0004))
            else:
                ok = False
        except Exception:
            ok = False
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    return ok


# ------------------------------------------------------------------ #
# Màu sắc chủ đề Sakura
# ------------------------------------------------------------------ #
def fg(rgb):
    return ESC + "38;2;%d;%d;%dm" % rgb


def bg(rgb):
    return ESC + "48;2;%d;%d;%dm" % rgb


def col(rgb):
    return "" if NOCOLOR else fg(rgb)


def acc():
    return col(ACCENT)


S_R    = ESC + "0m" if not NOCOLOR else ""
S_BOLD = ESC + "1m" if not NOCOLOR else ""
S_DIM  = ESC + "2m" if not NOCOLOR else ""
S_IT   = ESC + "3m" if not NOCOLOR else ""

C_PINK_L = (255, 222, 236)
C_PINK_M = (255, 183, 213)
C_PINK   = (255, 126, 182)
C_PINK_D = (226,  80, 146)
C_RED    = (255,  96,  96)
C_YEL    = (255, 200,  90)
C_GRN    = (150, 235, 170)
C_CYA    = (150, 220, 235)
C_PUR    = (205, 155, 255)
C_GRY    = (150, 142, 152)
C_WHT    = (245, 240, 246)


def cute(ch):
    """Ký tự trang trí — ASCII-only mode thì thay bằng ký tự phổ thông."""
    if not ASCII_UI:
        return ch
    return {"❀": "*", "✿": "*", "•": "-", "❯": ">", "⚠": "!", "✔": "+",
            "╭": "+", "╮": "+", "╰": "+", "╯": "+", "─": "-", "│": "|",
            "▕": "|", "▏": "|", "█": "#", "░": "-", "▀": "#"}.get(ch, ch)


def petal():
    return cute("❀")


# ------------------------------------------------------------------ #
# Box bo góc tròn (không có góc nhọn!) + banner
# ------------------------------------------------------------------ #
_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def vis_len(s):
    return len(_ANSI_RE.sub("", s))


def pad(s, width, align="l"):
    """Căn dòng vào đúng width (theo chiều dài hiển thị, bỏ ANSI)."""
    s = _ANSI_RE.sub("", s)
    d = width - vis_len(s)
    if d <= 0:
        return s
    if align == "r":
        return " " * d + s
    if align == "c":
        left = d // 2
        return " " * left + s + " " * (d - left)
    return s + " " * d


def wrap_line(s, width):
    out = []
    for ln in s.split("\n"):
        if vis_len(ln) <= width:
            out.append(ln)
        else:
            out.extend(textwrap.wrap(_ANSI_RE.sub("", ln), width,
                                     break_long_words=True) or [""])
    return out


def box(title, lines, rgb=None, width=62):
    """Vẽ hộp bo góc tròn ╭ ─ ╮ │ ╰ ─ ╯, tiêu đề nhô lên viền."""
    rgb = rgb or ACCENT
    c  = col(rgb)
    cl = col(C_PINK_L) if rgb == ACCENT else c
    inner = width - 2
    top = (cute("╭") + cute("─") + " " + title + " " +
           cute("─") * max(0, inner - vis_len(title) - 3) + cute("╮")) \
        if title else cute("╭") + cute("─") * inner + cute("╮")
    print(c + top + S_R)
    for raw in lines:
        for ln in wrap_line(raw, inner - 2):
            print(c + cute("│") + S_R + " " + cl + pad(ln, inner - 2) + " " + c + cute("│") + S_R)
    print(c + cute("╰") + cute("─") * inner + cute("╯") + S_R)


def warn_box(lines, width=62):
    box("⚠ CẢNH BÁO / WARNING", lines, rgb=C_RED, width=width)


def hline(ch="─", width=62, rgb=None):
    print(col(rgb or ACCENT) + cute(ch) * width + S_R)


def petal_row(width=62):
    rng = random.Random()
    shades = [C_PINK_L, C_PINK_M, C_PINK, C_PINK_D]
    cells = []
    for i in range(width):
        if rng.random() < 0.14:
            cells.append(col(shades[rng.randrange(len(shades))]) + petal() + S_R)
        else:
            cells.append(" ")
    print("".join(cells))


def banner():
    print()
    petal_row()
    t1 = "  %s  ·  %s  " % (APP, SUBTITLE)
    print(col(C_PINK_L) + S_BOLD + pad(t1, 62, "c") + S_R)
    t2 = "v%s · CMD Edition · Sakura Pink Theme · rounded" % VERSION
    print(col(C_PINK_D) + pad(t2, 62, "c") + S_R)
    petal_row()
    print()


def rule(width=62):
    print(col(C_PINK_D) + cute("─") * width + S_R)


# ------------------------------------------------------------------ #
# In / nhập an toàn
# ------------------------------------------------------------------ #
def p(s=""):
    print(s)


def pw(rgb, s, bold=False):
    print((col(rgb) + (S_BOLD if bold else "")) + s + S_R)


def ok(msg):
    pw(C_GRN, "  ✔ " + msg)


def warn(msg):
    pw(C_YEL, "  ⚠ " + msg)


def err(msg):
    pw(C_RED, "  ✖ " + msg)


def info(msg):
    pw(C_CYA, "  ℹ " + msg)


def sim_line(s):
    pw(C_YEL, "  [SIM] " + s)


def ask(prompt=None):
    """input() an toàn: hết stream (EOF) -> MenuQuit; Ctrl+C -> đẩy lên trên."""
    global EOF_HIT
    try:
        return input(prompt if prompt is not None else "").strip()
    except EOFError:
        EOF_HIT = True
        raise MenuQuit()
    except KeyboardInterrupt:
        raise


def confirm(question, danger=False, default_no=True):
    """
    Hỏi xác nhận. danger=True -> bắt buộc gõ YES (việc nguy hiểm cao).
    Trả về True/False. MenuQuit/Ctrl+C coi như từ chối.
    --yes (CLI) tự đồng ý HẾT — chỉ dùng cho automation, cẩn thận!
    """
    if ARGS is not None and getattr(ARGS, "yes", False):
        return True
    try:
        if danger:
            pw(C_RED, "  ⚠⚠ " + question + "  (" + tr("type_yes") + ")", bold=True)
            a = ask(col(C_RED) + "    " + cute("❯") + " YES/NO > " + S_R)
            return a.upper() == "YES"
        pw(C_YEL, "  ? " + question + " " + tr("yes_no_hint"))
        a = ask(col(C_YEL) + "    " + cute("❯") + " (y/N) > " + S_R)
        return a.lower() in ("y", "yes", "co", "c", "d", "có")
    except (MenuQuit, KeyboardInterrupt):
        p()
        return False


def pause(msg=None):
    if globals().get("_PAUSE_OFF"):
        return
    try:
        ask(msg if msg is not None else S_DIM + "  " + tr("press_enter") + S_R)
    except (MenuQuit, KeyboardInterrupt):
        p()


def clear():
    if not NOCOLOR and sys.stdout.isatty():
        print(ESC + "2J" + ESC + "H", end="")
    else:
        os.system("cls" if IS_WIN else "clear")


# ------------------------------------------------------------------ #
# UUID theo máy + profile người dùng (mới / cũ)
# ------------------------------------------------------------------ #
def machine_uuid():
    """UUID ổn định của MÁY (không phải của user) — dùng để lưu profile."""
    if IS_WIN:
        try:
            import winreg
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                               r"SOFTWARE\Microsoft\Cryptography")
            v, _ = winreg.QueryValueEx(k, "MachineGuid")
            k.Close()
            return str(v)
        except Exception:
            pass
    for pth in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
        try:
            with open(pth, "r") as f:
                s = f.read().strip()
            if s:
                return s[:32]
        except Exception:
            pass
    try:
        raw = "%s|%s" % (platform.node(), uuid_node())
        return "fb-" + hashlib.sha1(raw.encode()).hexdigest()[:24]
    except Exception:
        return "fb-" + hashlib.sha1(platform.node().encode()).hexdigest()[:24]


def uuid_node():
    import uuid as _u
    return _u.getnode()


def now_iso():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def app_dir():
    if IS_WIN:
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        d = os.path.join(base, "SakuraTool")
    else:
        d = os.path.join(os.path.expanduser("~"), ".sakura-tool")
    os.makedirs(d, exist_ok=True)
    return d


APP_DIR      = app_dir()
PROFILE_PATH = os.path.join(APP_DIR, "sakura_profile.json")
BACKUP_DIR   = os.path.join(APP_DIR, "SakuraBackups")
DISABLED_DIR = os.path.join(APP_DIR, "disabled_startup")
STARTUP_BK   = os.path.join(APP_DIR, "startup_backup.json")
CONFIG_LOG   = os.path.join(APP_DIR, "cmd_log.txt")


def load_profile():
    """Trả về True nếu đây là NGƯỜI DÙNG MỚI (chưa có profile hoặc khác máy)."""
    global PROFILE
    uid = machine_uuid()
    data = None
    try:
        with open(PROFILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = None
    if not isinstance(data, dict) or data.get("uuid") != uid:
        PROFILE = {
            "uuid": uid,
            "created": now_iso(),
            "visits": 0,
            "lang": None,
            "theme": "sakura",
            "tweaks": [],           # id các tweak đã áp dụng (chưa revert)
            "onboarding_done": False,
            "bench_history": [],    # kết quả benchmark v5.0.0 (tối đa 10)
            "last_run": now_iso(),
        }
        return True
    data.setdefault("theme", "sakura")
    data.setdefault("tweaks", [])
    data.setdefault("onboarding_done", False)
    data.setdefault("visits", 0)
    data.setdefault("bench_history", [])
    PROFILE = data
    return False


def save_profile():
    PROFILE["last_run"] = now_iso()
    try:
        tmp = PROFILE_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(PROFILE, f, ensure_ascii=False, indent=2)
        os.replace(tmp, PROFILE_PATH)
    except Exception as e:
        err(tr("profile_save_fail") % e)


def reset_profile():
    try:
        if os.path.isfile(PROFILE_PATH):
            os.remove(PROFILE_PATH)
        return True
    except Exception:
        return False


def short_uuid(n=6):
    u = str(PROFILE.get("uuid", "?"))
    return u[:n] + "…" + u[-4:] if len(u) > n + 4 else u


def set_theme(name):
    global ACCENT
    ACCENT = THEMES.get(name, THEMES["sakura"])


# ------------------------------------------------------------------ #
# Chạy lệnh hệ thống — SIM (dry-run) khi cần
# ------------------------------------------------------------------ #
def _as_str(cmd):
    return " ".join(cmd) if isinstance(cmd, (list, tuple)) else str(cmd)


def run(cmd, timeout=300, show=True):
    """Thực thi lệnh thật (Windows) hoặc mô phỏng. cmd: list hoặc chuỗi."""
    s = _as_str(cmd)
    if DRY_RUN:
        if show:
            sim_line(s)
        CMD_LOG.append("[SIM] " + s)
        return (0, "", "")
    try:
        r = subprocess.run(cmd if isinstance(cmd, (list, tuple)) else s,
                           capture_output=True, text=True,
                           shell=isinstance(cmd, str),
                           timeout=timeout, errors="replace")
        CMD_LOG.append(s)
        return (r.returncode, r.stdout or "", r.stderr or "")
    except Exception as e:
        err("%s: %s" % (tr("cmd_fail"), e))
        return (1, "", str(e))


def run_read(cmd, timeout=120):
    """Chỉ ĐỌC (an toàn) — chạy thật ở cả SIM để có dữ liệu thật khi có thể."""
    try:
        r = subprocess.run(cmd if isinstance(cmd, (list, tuple)) else _as_str(cmd),
                           capture_output=True, text=True,
                           shell=isinstance(cmd, str),
                           timeout=timeout, errors="replace")
        return (r.returncode, r.stdout or "", r.stderr or "")
    except Exception:
        return (127, "", "")


def ps(script, timeout=600, show=True):
    """PowerShell — Windows only; SIM in ra màn hình."""
    if DRY_RUN or not IS_WIN:
        if show:
            sim_line("PS> " + script.replace("\n", " ; "))
        CMD_LOG.append("[SIM-PS] " + script)
        return (0, "", "")
    return run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                "-Command", script], timeout=timeout, show=show)


def ps_read(script, timeout=120):
    if IS_WIN:
        return run_read(["powershell", "-NoProfile", "-ExecutionPolicy",
                         "Bypass", "-Command", script], timeout=timeout)
    return (127, "", "")


def reg_add(key, name, value, typ="REG_DWORD"):
    return run(["reg", "add", key, "/v", name, "/t", typ, "/d", str(value), "/f"])


def reg_del(key, name=None):
    c = ["reg", "delete", key, "/f"] + (["/v", name] if name else [])
    return run(c)


def reg_query(key, name=None):
    """Đọc registry — Windows thật; SIM trả về chuỗi mô phỏng rỗng."""
    if IS_WIN:
        return run_read(["reg", "query", key] + (["/v", name] if name else []))
    if DRY_RUN:
        return (0, "", "")
    return (1, "", "")


def reg_export(key, path):
    return run(["reg", "export", key, path, "/y"])


def reg_import(path):
    return run(["reg", "import", path])


def svc_cmd(action, name, extra=None):
    return run(["sc", action, name] + (extra or []))


def is_admin():
    try:
        if IS_WIN:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        return os.geteuid() == 0
    except Exception:
        return False


def mode_badge():
    if DRY_RUN:
        return col(C_YEL) + S_BOLD + "[SIM dry-run]" + S_R
    if is_admin():
        return col(C_GRN) + S_BOLD + "[ADMIN]" + S_R
    return col(C_CYA) + "[USER]" + S_R


def human(n):
    n = float(max(0, n))
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            return ("%.1f %s" % (n, u)) if u != "B" else ("%d B" % n)
        n /= 1024.0


def set_lang(lang):
    global LANG
    LANG = "en" if str(lang).lower().startswith("e") else "vi"
    PROFILE["lang"] = LANG
