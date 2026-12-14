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


# ==================================================================== #
# Đa ngôn ngữ (VI / EN) — người mới được hỏi chọn
# ==================================================================== #
T = {
    # ---- chung ----
    "app_tag":       {"vi": "Đa-tool tối ưu hệ thống · Sakura Pink · bo góc tròn",
                      "en": "All-in-one system optimizer · Sakura Pink · rounded UI"},
    "press_enter":   {"vi": "Nhấn ENTER để tiếp tục (Ctrl+C = quay lại)...",
                      "en": "Press ENTER to continue (Ctrl+C = go back)..."},
    "yes_no_hint":   {"vi": "(y = có, ENTER = không)",
                      "en": "(y = yes, ENTER = no)"},
    "type_yes":      {"vi": "gõ đúng chữ YES để xác nhận",
                      "en": "type YES exactly to confirm"},
    "cancelled":     {"vi": "Đã hủy — không đổi gì cả.",
                      "en": "Cancelled — nothing changed."},
    "done":          {"vi": "Hoàn tất!",
                      "en": "Done!"},
    "back":          {"vi": "0. Quay lại menu chính",
                      "en": "0. Back to main menu"},
    "invalid":       {"vi": "Lựa chọn không hợp lệ, bro chọn lại nhé.",
                      "en": "Invalid choice, please pick again."},
    "eof_exit":      {"vi": "(Hết input — thoát an toàn.)",
                      "en": "(Input ended — exiting safely.)"},
    "bye":           {"vi": "Tạm biệt bro! Hẹn gặp lại ❀",
                      "en": "Bye bro! See you ❀"},
    "ctrlc_back":    {"vi": "(Ctrl+C — quay lại menu)",
                      "en": "(Ctrl+C — back to menu)"},
    "working":       {"vi": "Đang xử lý...",
                      "en": "Working..."},
    "need_win":      {"vi": "Mục này chỉ thực thi thật trên Windows (ở đây đang SIM).",
                      "en": "This section truly executes only on Windows (SIM here)."},
    "sim_mode_note": {"vi": "SIM dry-run: mọi lệnh chỉ ĐƯỢC IN RA, không đổi hệ thống.",
                      "en": "SIM dry-run: every command is printed, nothing is changed."},
    "cmd_fail":      {"vi": "Lệnh lỗi",
                      "en": "Command failed"},
    "profile_save_fail": {"vi": "Không lưu được profile: %s",
                          "en": "Cannot save profile: %s"},
    "not_found":     {"vi": "Không tìm thấy: %s",
                      "en": "Not found: %s"},
    "none_yet":      {"vi": "(chưa có gì)",
                      "en": "(nothing yet)"},

    # ---- header ----
    "guest_new":     {"vi": "KHÁCH MỚI",
                      "en": "NEW USER"},
    "guest_old":     {"vi": "KHÁCH QUEN",
                      "en": "RETURNING USER"},
    "visits_n":      {"vi": "lần dùng thứ %d",
                      "en": "visit #%d"},
    "uuid_label":    {"vi": "UUID máy",
                      "en": "Machine UUID"},
    "lang_label":    {"vi": "Ngôn ngữ",
                      "en": "Language"},
    "mode_sim":      {"vi": "SIM dry-run",
                      "en": "SIM dry-run"},
    "tweaks_active": {"vi": "tweak đang áp dụng",
                      "en": "tweaks active"},

    # ---- menu chính ----
    "menu_title":    {"vi": "DANH MỤC — chọn số để vào (1-9, 0, R, Q)",
                      "en": "MENU — pick a number (1-9, 0, R, Q)"},
    "m1":  {"vi": "Tổng quan — Dashboard CPU / RAM / Disk",
            "en": "Overview — CPU / RAM / Disk dashboard"},
    "m2":  {"vi": "Dọn dẹp — Disk + RAM CÙNG LÚC",
            "en": "Cleanup — Disk + RAM at once"},
    "m3":  {"vi": "Gaming Mode — tối ưu chơi game",
            "en": "Gaming Mode — game optimizations"},
    "m4":  {"vi": "Tinh chỉnh — System Tweaks",
            "en": "Tweaks — system tweaks"},
    "m5":  {"vi": "App Optimizer — khởi động / cache / DNS / ưu tiên",
            "en": "App Optimizer — startup / cache / DNS / priority"},
    "m6":  {"vi": "Fixes — sửa lỗi (SCREENSHOT, mạng, Update...)",
            "en": "Fixes — repair (SCREENSHOT, network, Update...)"},
    "m7":  {"vi": "Dịch vụ — Windows Services",
            "en": "Services — Windows services"},
    "m8":  {"vi": "Tiến trình — Processes",
            "en": "Processes"},
    "m9":  {"vi": "Backup && Restore — tạo / dùng backup",
            "en": "Backup && Restore — create / use backup"},
    "m0":  {"vi": "Settings — ngôn ngữ, theme, XUẤT CONFIG",
            "en": "Settings — language, theme, EXPORT CONFIG"},
    "mr":  {"vi": "Revert nhanh toàn bộ tweak đã áp dụng",
            "en": "Quick-revert every applied tweak"},
    "mq":  {"vi": "Thoát",
            "en": "Quit"},
    "prompt_cat":    {"vi": "❀ Chọn danh mục ❯ ",
                      "en": "❀ Pick a category ❯ "},
    "revert_all_q":  {"vi": "Revert TOÀN BỘ %d tweak đã áp dụng?",
                      "en": "Revert ALL %d applied tweaks?"},
    "revert_all_ok": {"vi": "Đã revert %d tweak.",
                      "en": "Reverted %d tweaks."},
    "revert_none":   {"vi": "Không có tweak nào đang áp dụng.",
                      "en": "No active tweaks to revert."},

    # ---- onboarding ----
    "ob_lang_q":     {"vi": "Chọn ngôn ngữ / Choose language:",
                      "en": "Choose language / Chọn ngôn ngữ:"},
    "ob_lang_saved": {"vi": "Đã lưu ngôn ngữ — lần sau không hỏi lại (lưu theo UUID máy).",
                      "en": "Language saved — won't ask again (stored by machine UUID)."},
    "ob_p1_title":   {"vi": "GIỚI THIỆU (1/3) — Sakura Tool là gì?",
                      "en": "WELCOME (1/3) — what is Sakura Tool?"},
    "ob_p1": {"vi": "• Đa-tool tối ưu Windows chạy bằng CMD: dashboard CPU/RAM/Disk,\n"
                    "  dọn dẹp Disk+RAM cùng lúc, Gaming Mode, tinh chỉnh, sửa lỗi,\n"
                    "  quản lý dịch vụ & tiến trình, và Backup && Restore.\n"
                    "• Có 9 danh mục (mục 9 là Backup && Restore) + 0 Settings để\n"
                    "  xuất config, đổi ngôn ngữ/theme.\n"
                    "• Giao diện Sakura hồng, bo góc tròn, mọi thao tác lớn đều hỏi xác nhận.",
             "en": "• A CMD-based Windows multi-optimizer: CPU/RAM/Disk dashboard,\n"
                   "  disk+RAM cleanup at once, Gaming Mode, tweaks, fixes,\n"
                   "  services & processes manager, plus Backup && Restore.\n"
                   "• 9 categories (9 = Backup && Restore) + 0 Settings for config\n"
                   "  export, language/theme.\n"
                   "• Sakura pink rounded UI; every risky action asks for confirmation."},
    "ob_p2_title":   {"vi": "CẢNH BÁO (2/3) — ĐỌC KỸ NHÉ!",
                      "en": "WARNINGS (2/3) — READ CAREFULLY!"},
    "ob_p2": {"vi": "• Nên TẠO BACKUP (mục 9) TRƯỚC khi tinh chỉnh bất cứ thứ gì.\n"
                    "• Nên chạy bằng quyền ADMIN để tweak áp dụng đủ.\n"
                    "• Tắt dịch vụ / kill tiến trình / sửa registry có thể làm mất\n"
                    "  ổn định hệ thống nếu chọn sai — đọc mô tả từng mục.\n"
                    "• SFC/DISM chạy rất lâu, có thể cần khởi động lại.\n"
                    "• Tool cung cấp nguyên trạng (as-is) — tự chịu rủi ro khi dùng.",
             "en": "• CREATE A BACKUP (menu 9) BEFORE tweaking anything.\n"
                   "• Run as ADMIN so tweaks fully apply.\n"
                   "• Disabling services / killing processes / registry edits can\n"
                   "  destabilize the system if chosen badly — read descriptions.\n"
                   "• SFC/DISM take a long time and may require a reboot.\n"
                   "• Tool is provided as-is — use at your own risk."},
    "ob_p3_title":   {"vi": "HƯỚNG DẪN NHANH (3/3)",
                      "en": "QUICK GUIDE (3/3)"},
    "ob_p3": {"vi": "• Chọn danh mục bằng số 1-9; 0 = Settings; R = revert nhanh; Q = thoát.\n"
                    "• Ctrl+C ở bất kỳ đâu = quay lại menu (không hỏng gì).\n"
                    "• Mọi việc nguy hiểm: tool hiện CẢNH BÁO ĐỎ, việc cao nhất phải gõ YES.\n"
                    "• Trên máy không phải Windows, tool chạy SIM dry-run (chỉ in lệnh).\n"
                    "• Profile (người mới/cũ, ngôn ngữ, theme) lưu theo UUID của máy.",
             "en": "• Pick categories 1-9; 0 = Settings; R = quick revert; Q = quit.\n"
                   "• Ctrl+C anywhere = back to menu (nothing breaks).\n"
                   "• Risky actions show a RED warning; the riskiest require typing YES.\n"
                   "• On non-Windows systems the tool runs in SIM dry-run (prints only).\n"
                   "• Your profile (new/returning, language, theme) is saved by machine UUID."},
    "ob_p4_title": {"vi": "★ PHÍM ĐẶC BIỆT (v5.0.0) ★",
                    "en": "★ SPECIAL KEYS (v5.0.0) ★"},
    "ob_p4": {"vi": "• [A] AUTO-OPTIMIZE — 1 phím: dọn RAM + disk an toàn + toàn bộ\n"
                    "  tweak mức thấp. Hỏi trước khi chạy, không đụng file cá nhân.\n"
                    "• [B] BENCHMARK — đo SAKURA SCORE 0-1000 + xếp hạng + lưu lịch sử.\n"
                    "• [N] NETWORK TEST — đo ping 6 máy chủ, gợi ý DNS nhanh nhất.\n"
                    "• [M] LIVE MONITOR — dashboard tự refresh, mascot Sakura theo dõi.\n"
                    "• [P] EXPORT REPORT — xuất báo cáo hệ thống ra file .txt.",
             "en": "• [A] AUTO-OPTIMIZE — one key: RAM + safe disk cleanup + all\n"
                   "  low-risk tweaks. Asks first, never touches personal files.\n"
                   "• [B] BENCHMARK — SAKURA SCORE 0-1000 + rank + saved history.\n"
                   "• [N] NETWORK TEST — ping 6 servers, fastest-DNS hint.\n"
                   "• [M] LIVE MONITOR — auto-refresh dashboard + Sakura mascot.\n"
                   "• [P] EXPORT REPORT — full system report to a .txt file."},
    "ob_saved":      {"vi": "Đã lưu profile người dùng mới theo UUID máy ✔",
                      "en": "New-user profile saved by machine UUID ✔"},

    # ---- dashboard ----
    "dash_title":    {"vi": "Tổng quan hệ thống",
                      "en": "System overview"},
    "dash_cpu":      {"vi": "CPU",
                      "en": "CPU"},
    "dash_ram":      {"vi": "RAM",
                      "en": "RAM"},
    "dash_disk":     {"vi": "Đĩa",
                      "en": "Disk"},
    "dash_uptime":   {"vi": "Uptime",
                      "en": "Uptime"},
    "dash_host":     {"vi": "Máy",
                      "en": "Host"},
    "dash_top":      {"vi": "Top RAM",
                      "en": "Top RAM"},
    "dash_live_q":   {"vi": "Tự làm mới 2s/lần? (y/N — Ctrl+C để dừng)",
                      "en": "Auto-refresh every 2s? (y/N — Ctrl+C to stop)"},
    "dash_loading":  {"vi": "Đang đo CPU...",
                      "en": "Measuring CPU..."},
    "dash_psutil_hint": {"vi": "(Cài psutil để có số liệu mượt hơn: pip install psutil)",
                         "en": "(Install psutil for smoother stats: pip install psutil)"},

    # ---- cleanup ----
    "cl_title":      {"vi": "Dọn dẹp Disk + RAM cùng lúc",
                      "en": "Disk + RAM combined cleanup"},
    "cl_scan":       {"vi": "Đang quét rác...",
                      "en": "Scanning junk..."},
    "cl_found":      {"vi": "Tìm thấy rác: %s (%d file)",
                      "en": "Junk found: %s (%d files)"},
    "cl_targets":    {"vi": "Các vị trí quét",
                      "en": "Scan locations"},
    "cl_pick":       {"vi": "ENTER = dọn TẤT CẢ, hoặc chọn số (vd 1,3,5), hoặc 0 = hủy",
                      "en": "ENTER = clean ALL, or numbers (e.g. 1,3,5), or 0 = cancel"},
    "cl_del_warn":   {"vi": "XÓA FILE RÁC thật (không thể hoàn tác). Tiếp tục?",
                      "en": "Really DELETE junk files (irreversible). Continue?"},
    "cl_del_done":   {"vi": "Đã xóa: %s (bỏ qua %d file bị khóa/không truy cập được)",
                      "en": "Deleted: %s (skipped %d locked/unreadable files)"},
    "cl_ram_before": {"vi": "RAM trống trước",
                      "en": "Free RAM before"},
    "cl_ram_after":  {"vi": "RAM trống sau",
                      "en": "Free RAM after"},
    "cl_ram_freed":  {"vi": "RAM giải phóng thêm: ~%s",
                      "en": "Extra RAM freed: ~%s"},
    "cl_ram_how":    {"vi": "Gọi EmptyWorkingSet cho %d tiến trình (đưa working set về pagefile)",
                      "en": "Called EmptyWorkingSet on %d processes (trim working set)"},
    "cl_ram_linux":  {"vi": "Linux: cần quyền root để drop caches.",
                      "en": "Linux: root required to drop caches."},
    "cl_combo_done": {"vi": "Dọn dẹp xong: Disk -%s · RAM +%s",
                      "en": "Cleanup finished: Disk -%s · RAM +%s"},
    "cl_prefetch":   {"vi": "Prefetch (Windows tự quản, dọn nhiều lần có thể chậm open app tạm thời)",
                      "en": "Prefetch (Windows-managed; may slow app launch briefly)"},
    "cl_wucache":    {"vi": "Cache Windows Update (sẽ tạm dừng wuauserv rồi bật lại)",
                      "en": "Windows Update cache (stops wuauserv, restarts it after)"},
    "cl_rb":         {"vi": "Thùng rác (Recycle Bin) — XÓA SẠCH toàn bộ",
                      "en": "Recycle Bin — EMPTY completely"},
    "cl_browsers":   {"vi": "Cache trình duyệt (Chrome/Edge/Firefox — đóng trình duyệt trước)",
                      "en": "Browser caches (Chrome/Edge/Firefox — close browsers first)"},
    "cl_sim_note":   {"vi": "SIM: chỉ mô phỏng, không xóa file thật.",
                      "en": "SIM: simulation only, no real deletion."},
    "cl_cleaning":   {"vi": "Đang dọn %s ...",
                      "en": "Cleaning %s ..."},
    "cl_freeing":    {"vi": "Đang giải phóng RAM...",
                      "en": "Freeing RAM..."},
    "cl_noadmin":    {"vi": "Không có quyền admin — một số vị trí sẽ bị bỏ qua.",
                      "en": "No admin rights — some locations will be skipped."},

    # ---- tweaks ----
    "tw_title_g":    {"vi": "Gaming Mode — bộ tối ưu chơi game",
                      "en": "Gaming Mode — game optimizations"},
    "tw_title_s":    {"vi": "Tinh chỉnh hệ thống (Tweaks)",
                      "en": "System tweaks"},
    "tw_hint":       {"vi": "Chọn số cách nhau bởi dấu phẩy (vd 1,3,4) | a = TẤT CẢ | r = revert | 0 = lại",
                      "en": "Numbers separated by commas (e.g. 1,3,4) | a = ALL | r = revert | 0 = back"},
    "tw_pick":       {"vi": "❀ Chọn tweak ❯ ",
                      "en": "❀ Pick tweaks ❯ "},
    "tw_apply_q":    {"vi": "Áp dụng %d tweak đã chọn? (đã có backup chưa?)",
                      "en": "Apply %d selected tweak(s)? (made a backup yet?)"},
    "tw_applied":    {"vi": "Đã áp dụng: %s",
                      "en": "Applied: %s"},
    "tw_revert_q":   {"vi": "Revert các tweak trong mục này?",
                      "en": "Revert tweaks in this section?"},
    "tw_reverted":   {"vi": "Đã revert: %s",
                      "en": "Reverted: %s"},
    "tw_no_active":  {"vi": "Không có tweak nào của mục này đang bật.",
                      "en": "No tweaks of this section are active."},
    "tw_risk_low":   {"vi": "rủi ro thấp",
                      "en": "low risk"},
    "tw_risk_med":   {"vi": "rủi ro trung bình",
                      "en": "medium risk"},
    "tw_risk_high":  {"vi": "RỦI RO CAO",
                      "en": "HIGH RISK"},
    "tw_high_warn":  {"vi": "Tweak rủi ro cao — hãy chắc bro có backup (mục 9)!",
                      "en": "High-risk tweak — make sure you have a backup (menu 9)!"},
    "tw_explorer_hint": {"vi": "(Một số thay đổi cần khởi động lại Explorer hoặc đăng xuất mới ăn)",
                         "en": "(Some changes need Explorer restart or re-login to apply)"},
    "tw_fso_ask":    {"vi": "Nhập đường dẫn file .exe của game (vd C:\\Games\\game.exe):",
                      "en": "Enter the game .exe path (e.g. C:\\Games\\game.exe):"},
    "tw_fso_bad":    {"vi": "Đường dẫn không tồn tại hoặc không phải .exe.",
                      "en": "Path doesn't exist or isn't an .exe."},
    "tw_fso_done":   {"vi": "Đã tắt Fullscreen Optimization + ưu tiên cao cho: %s",
                      "en": "Disabled Fullscreen Optimization + high priority for: %s"},
    "tw_ram_item":   {"vi": "Dọn RAM nhanh trước khi vào game",
                      "en": "Quick RAM clean before launching game"},
    "tw_wu_warn":    {"vi": "Tắt Windows Update ĐẾN KHI revert (mất cập nhật bảo mật!)",
                      "en": "Disable Windows Update UNTIL reverted (misses security updates!)"},
    "tw_state_on":   {"vi": "[ĐANG BẬT]",
                      "en": "[ACTIVE]"},
    "tw_state_off":  {"vi": "[          ]",
                      "en": "[       ]"},
    "tw_reboot_note": {"vi": "Khởi động lại máy để một số tweak ăn hẳn.",
                       "en": "Reboot for some tweaks to fully apply."},

    # ---- gaming menu ----
    "gm_1":          {"vi": "Danh sách tweak Gaming (áp dụng / revert)",
                      "en": "Gaming tweak list (apply / revert)"},
    "gm_2":          {"vi": "Tắt Fullscreen Optimization cho 1 game (.exe)",
                      "en": "Disable Fullscreen Optimization for a game (.exe)"},
    "gm_3":          {"vi": "Dọn RAM nhanh trước khi vào game",
                      "en": "Quick RAM clean before gaming"},

    # ---- app optimizer ----
    "ao_title":      {"vi": "App Optimizer",
                      "en": "App Optimizer"},
    "ao_1":          {"vi": "Quản lý khởi động cùng Windows",
                      "en": "Manage startup programs"},
    "ao_2":          {"vi": "Dọn cache app phổ biến (Chrome/Edge/Steam/Discord...)",
                      "en": "Clean common app caches (Chrome/Edge/Steam/Discord...)"},
    "ao_3":          {"vi": "Đổi DNS cho toàn bộ card mạng (1.1.1.1 / 8.8.8.8)",
                      "en": "Set DNS on all adapters (1.1.1.1 / 8.8.8.8)"},
    "ao_4":          {"vi": "Đặt ưu tiên tiến trình (Priority)",
                      "en": "Set process priority"},
    "st_title":      {"vi": "Khởi động cùng Windows",
                      "en": "Startup programs"},
    "st_none":       {"vi": "Không thấy entry nào.",
                      "en": "No startup entries found."},
    "st_disable_q":  {"vi": "Chọn số entry muốn TẮT khởI động (vd 1,2), a = tất cả, 0 = lại",
                      "en": "Pick entries to DISABLE (e.g. 1,2), a = all, 0 = back"},
    "st_disabled":   {"vi": "Đã tắt %d entry (lưu vào backup để bật lại được).",
                      "en": "Disabled %d entr(ies) (saved to backup for re-enable)."},
    "st_restore_q":  {"vi": "Bật lại các entry đã tắt trước đây?",
                      "en": "Re-enable previously disabled entries?"},
    "st_restored":   {"vi": "Đã bật lại %d entry.",
                      "en": "Re-enabled %d entr(ies)."},
    "cache_scan":    {"vi": "Đang quét cache...",
                      "en": "Scanning caches..."},
    "cache_pick":    {"vi": "ENTER = dọn tất cả, hoặc chọn số, 0 = hủy",
                      "en": "ENTER = clean all, or pick numbers, 0 = cancel"},
    "dns_cur":       {"vi": "DNS hiện tại (SIM không đọc được): sẽ set 1.1.1.1 + 8.8.8.8",
                      "en": "Current DNS (unreadable in SIM): will set 1.1.1.1 + 8.8.8.8"},
    "dns_set_q":     {"vi": "Set DNS 1.1.1.1 + 8.8.8.8 cho mọi card mạng?",
                      "en": "Set DNS 1.1.1.1 + 8.8.8.8 on all adapters?"},
    "dns_revert_q":  {"vi": "Reset DNS về mặc định (DHCP)?",
                      "en": "Reset DNS to default (DHCP)?"},
    "dns_done":      {"vi": "DNS xong — flush DNS cache.",
                      "en": "DNS done — flushing DNS cache."},
    "prio_ask_pid":  {"vi": "Nhập PID (xem ở mục 8 Tiến trình):",
                      "en": "Enter PID (see menu 8 Processes):"},
    "prio_ask_lvl":  {"vi": "Chọn mức: 1=Realtime(NGUY HIỂM) 2=High 3=AboveNormal 4=Normal 5=BelowNormal 6=Idle",
                      "en": "Level: 1=Realtime(DANGEROUS) 2=High 3=AboveNormal 4=Normal 5=BelowNormal 6=Idle"},
    "prio_done":     {"vi": "Đã đặt Priority cho PID %s: %s",
                      "en": "Priority set for PID %s: %s"},
    "prio_rt_warn":  {"vi": "Realtime có thể KHÓA hệ thống — chỉ dùng nếu thật sự hiểu!",
                      "en": "Realtime can FREEZE the system — only if you truly know!"},

    # ---- fixes ----
    "fx_title":      {"vi": "Fixes — sửa lỗi hệ thống",
                      "en": "Fixes — system repair"},
    "fx_1":          {"vi": "FIX SCREENSHOT (Snipping Tool / Win+Shift+S / PrtScn)",
                      "en": "FIX SCREENSHOT (Snipping Tool / Win+Shift+S / PrtScn)"},
    "fx_2":          {"vi": "Sửa mạng (flush DNS, reset winsock/tcp)",
                      "en": "Repair network (flush DNS, winsock/tcp reset)"},
    "fx_3":          {"vi": "Sửa Windows Update (SoftwareDistribution)",
                      "en": "Repair Windows Update (SoftwareDistribution)"},
    "fx_4":          {"vi": "Sửa Microsoft Store (wsreset)",
                      "en": "Repair Microsoft Store (wsreset)"},
    "fx_5":          {"vi": "Khởi động lại Explorer",
                      "en": "Restart Explorer"},
    "fx_6":          {"vi": "SFC /scannow (rất lâu ~10-30 phút)",
                      "en": "SFC /scannow (long, ~10-30 min)"},
    "fx_7":          {"vi": "DISM RestoreHealth (rất lâu, cần mạng)",
                      "en": "DISM RestoreHealth (very long, needs network)"},
    "fx_8":          {"vi": "Sửa âm thanh (restart AudioSrv)",
                      "en": "Repair audio (restart AudioSrv)"},
    "fx_pick":       {"vi": "❀ Chọn fix ❯ ",
                      "en": "❀ Pick a fix ❯ "},
    "fx_shot_steps": {"vi": "Fix screenshot: 4 bước (re-register app, bật PrtScn, restart Explorer, dọn clipboard)",
                      "en": "Screenshot fix: 4 steps (re-register app, enable PrtScn, restart Explorer, clear clipboard)"},
    "fx_net_warn":   {"vi": "Reset winsock/tcp cần KHỞI ĐỘNG LẠI máy. Tiếp tục?",
                      "en": "Winsock/tcp reset needs a REBOOT. Continue?"},
    "fx_wu_warn":    {"vi": "Đổi tên SoftwareDistribution — Windows Update sẽ tải lại từ đầu. OK?",
                      "en": "Rename SoftwareDistribution — Windows Update redownloads. OK?"},
    "fx_sfc_warn":   {"vi": "SFC chạy 10-30 phút, đừng tắt máy. Chạy?",
                      "en": "SFC takes 10-30 min, don't power off. Run?"},
    "fx_dism_warn":  {"vi": "DISM cần mạng + rất lâu. Chạy?",
                      "en": "DISM needs network + long time. Run?"},
    "fx_step":       {"vi": "Bước %d/%d: %s",
                      "en": "Step %d/%d: %s"},
    "fx_store_note": {"vi": "wsreset sẽ mở cửa sổ Store rồi tự đóng.",
                      "en": "wsreset opens a Store window then closes it."},
    "fx_explorer_ok": {"vi": "Explorer đã khởi động lại.",
                       "en": "Explorer restarted."},

    # ---- services ----
    "sv_title":      {"vi": "Dịch vụ Windows (Services)",
                      "en": "Windows services"},
    "sv_actions":    {"vi": "Nhập: <số> s=start | x=stop | a=auto | d=demand | i=disable | vd: 2 i,3 x ; p = preset gaming ; 0 = lại",
                      "en": "Enter: <num> s=start | x=stop | a=auto | d=demand | i=disable | e.g. 2 i,3 x ; p = gaming preset ; 0 = back"},
    "sv_disable_warn": {"vi": "DISABLE dịch vụ có thể ảnh hưởng hệ thống. Chắc chưa?",
                        "en": "DISABLING a service can affect the system. Sure?"},
    "sv_preset_q":   {"vi": "Áp dụng PRESET GAMING (tắt DiagTrack/Fax/RemoteRegistry, Xbox=demand...)?",
                      "en": "Apply GAMING PRESET (disable DiagTrack/Fax/RemoteRegistry, Xbox=demand...)?"},
    "sv_bad":        {"vi": "Không hiểu: %s",
                      "en": "Cannot parse: %s"},
    "sv_done_act":   {"vi": "Đã thực thi: %s",
                      "en": "Executed: %s"},
    "sv_st_run":     {"vi": "RUNNING",
                      "en": "RUNNING"},
    "sv_st_stop":    {"vi": "STOPPED",
                      "en": "STOPPED"},
    "sv_st_dis":     {"vi": "DISABLED",
                      "en": "DISABLED"},
    "sv_st_unknown": {"vi": "UNKNOWN",
                      "en": "UNKNOWN"},
    "sv_auto":       {"vi": "Auto",
                      "en": "Auto"},
    "sv_demand":     {"vi": "Manual",
                      "en": "Manual"},

    # ---- processes ----
    "pr_title":      {"vi": "Tiến trình (Processes)",
                      "en": "Processes"},
    "pr_pid":        {"vi": "PID",
                      "en": "PID"},
    "pr_name":       {"vi": "Tên",
                      "en": "Name"},
    "pr_mem":        {"vi": "RAM",
                      "en": "MEM"},
    "pr_cpu":        {"vi": "CPU",
                      "en": "CPU"},
    "pr_hint":       {"vi": "k = kill theo PID | K = kill theo tên (hết instance) | p = priority | 0 = lại",
                      "en": "k = kill by PID | K = kill by name (all instances) | p = priority | 0 = back"},
    "pr_kill_q":     {"vi": "KILL tiến trình",
                      "en": "KILL process"},
    "pr_kill_warn":  {"vi": "Kill tiến trình có thể mất dữ liệu chưa lưu!",
                      "en": "Killing a process can lose unsaved data!"},
    "pr_byname":     {"vi": "Tên tiến trình (vd chrome.exe):",
                      "en": "Process name (e.g. chrome.exe):"},
    "pr_byname_cnt": {"vi": "Sẽ kill %d tiến trình tên '%s'. Chắc chưa?",
                      "en": "Will kill %d process(es) named '%s'. Sure?"},
    "pr_kill_done":  {"vi": "Đã kill: %s",
                      "en": "Killed: %s"},
    "pr_bad":        {"vi": "PID/tên không hợp lệ.",
                      "en": "Invalid PID/name."},
    "pr_none":       {"vi": "Không thấy tiến trình nào khớp.",
                      "en": "No matching process."},

    # ---- backup ----
    "bk_title":      {"vi": "Backup && Restore",
                      "en": "Backup && Restore"},
    "bk_1":          {"vi": "1. TẠO BACKUP (registry + services + startup + config)",
                      "en": "1. CREATE BACKUP (registry + services + startup + config)"},
    "bk_2":          {"vi": "2. DÙNG BACKUP (restore)",
                      "en": "2. USE BACKUP (restore)"},
    "bk_3":          {"vi": "3. Xem danh sách backup",
                      "en": "3. List backups"},
    "bk_4":          {"vi": "4. Xóa backup",
                      "en": "4. Delete a backup"},
    "bk_creating":   {"vi": "Đang tạo backup...",
                      "en": "Creating backup..."},
    "bk_created":    {"vi": "Backup xong: %s (%s)",
                      "en": "Backup done: %s (%s)"},
    "bk_no_reg":     {"vi": "(SIM/không phải Windows: bỏ qua export registry)",
                      "en": "(SIM/non-Windows: registry export skipped)"},
    "bk_list_title": {"vi": "Backup có trong máy",
                      "en": "Backups on this machine"},
    "bk_none":       {"vi": "Chưa có backup nào — hãy tạo (mục 1).",
                      "en": "No backups yet — create one (item 1)."},
    "bk_pick":       {"vi": "Chọn số backup cần dùng (0 = hủy):",
                      "en": "Pick backup number to use (0 = cancel):"},
    "bk_rest_warn":  {"vi": "RESTORE sẽ GHI ĐÈ registry + dịch vụ + startup bằng dữ liệu backup!",
                      "en": "RESTORE will OVERWRITE registry + services + startup with backup data!"},
    "bk_rest_done":  {"vi": "Restore xong từ: %s",
                      "en": "Restore finished from: %s"},
    "bk_del_pick":   {"vi": "Chọn số backup muốn XÓA (0 = hủy):",
                      "en": "Pick backup number to DELETE (0 = cancel):"},
    "bk_del_done":   {"vi": "Đã xóa: %s",
                      "en": "Deleted: %s"},
    "bk_sv_snap":    {"vi": "snapshot dịch vụ",
                      "en": "services snapshot"},
    "bk_reg_files":  {"vi": "%d file .reg",
                      "en": "%d .reg file(s)"},
    "bk_manifest":   {"vi": "manifest + config",
                      "en": "manifest + config"},
    "bk_import_done": {"vi": "Đã import %d file .reg.",
                       "en": "Imported %d .reg file(s)."},
    "bk_svc_done":   {"vi": "Đã phục hồi %d dịch vụ.",
                      "en": "Restored %d service(s)."},

    # ---- settings ----
    "se_title":      {"vi": "Settings",
                      "en": "Settings"},
    "se_1":          {"vi": "Đổi ngôn ngữ (VI / EN)",
                      "en": "Change language (VI / EN)"},
    "se_2":          {"vi": "Đổi theme màu accent",
                      "en": "Change accent theme"},
    "se_3":          {"vi": "XUẤT CONFIG (export ra file JSON)",
                      "en": "EXPORT CONFIG (export to JSON file)"},
    "se_4":          {"vi": "NHẬP CONFIG (import từ file JSON)",
                      "en": "IMPORT CONFIG (from JSON file)"},
    "se_5":          {"vi": "Xem lại intro animation (nếu có nexus_intro.py)",
                      "en": "Replay intro animation (if nexus_intro.py exists)"},
    "se_6":          {"vi": "Xem lại hướng dẫn cho người mới",
                      "en": "Replay newcomer guide"},
    "se_7":          {"vi": "RESET profile — trở thành người dùng mới",
                      "en": "RESET profile — become a new user again"},
    "se_8":          {"vi": "Thông tin & version",
                      "en": "About & version"},
    "se_lang_q":     {"vi": "1 = Tiếng Việt | 2 = English",
                      "en": "1 = Vietnamese | 2 = English"},
    "se_lang_ok":    {"vi": "Ngôn ngữ: Tiếng Việt ✔",
                      "en": "Language: English ✔"},
    "se_theme_q":    {"vi": "Chọn theme:",
                      "en": "Pick a theme:"},
    "se_theme_ok":   {"vi": "Theme đã đổi: %s ✔",
                      "en": "Theme changed: %s ✔"},
    "se_export_ok":  {"vi": "Đã xuất config: %s",
                      "en": "Config exported: %s"},
    "se_import_p":   {"vi": "Đường dẫn file config JSON:",
                      "en": "Path to config JSON file:"},
    "se_import_ok":  {"vi": "Đã nhập config (ngôn ngữ + theme đã áp dụng).",
                      "en": "Config imported (language + theme applied)."},
    "se_import_bad": {"vi": "File không hợp lệ (thiếu trường sakura_config/version).",
                      "en": "Invalid file (missing sakura_config/version fields)."},
    "se_reset_warn": {"vi": "RESET profile = mất trạng thái người cũ + list tweak. Chắc chưa?",
                      "en": "RESET profile = losing returning-user state + tweak list. Sure?"},
    "se_reset_ok":   {"vi": "Đã reset — lần chạy sau bro sẽ là NGƯỜI MỚI.",
                      "en": "Reset done — next launch you'll be a NEW user."},
    "se_intro_none": {"vi": "Không thấy nexus_intro.py cạnh tool.",
                      "en": "nexus_intro.py not found next to the tool."},
    "se_about": {"vi": "Sakura Tool — NEXUS Optimizer (CMD) v%s\n"
                       "Cảm hứng từ: winutil, Winhance, WinTune, GLTWEAKS, optimizerDuck\n"
                       "UI: Sakura Pink · bo góc tròn · hỗ trợ VI/EN · SIM dry-run an toàn",
                 "en": "Sakura Tool — NEXUS Optimizer (CMD) v%s\n"
                       "Inspired by: winutil, Winhance, WinTune, GLTWEAKS, optimizerDuck\n"
                       "UI: Sakura Pink · rounded corners · VI/EN · safe SIM dry-run"},

    # ---- themes ----
    "th_sakura":     {"vi": "Sakura Pink (chuẩn)",
                      "en": "Sakura Pink (default)"},
    "th_rose":       {"vi": "Rose Gold (hồng đào)",
                      "en": "Rose Gold"},
    "th_lavender":   {"vi": "Lavender (tím nhạt)",
                      "en": "Lavender"},
    "th_sky":        {"vi": "Sky Blue (xanh nhạt)",
                      "en": "Sky Blue"},

    # ---- v5.0.0 UPDATE BÁ ----
    "menu_new_badge": {"vi": "★ MỚI ★",
                       "en": "★ NEW ★"},
    "ma":            {"vi": "AUTO-OPTIMIZE — Mode BÁ (1 phím dọn tất cả)",
                      "en": "AUTO-OPTIMIZE — BÁ mode (one-key tune-up)"},
    "mb":            {"vi": "BENCHMARK — đo SAKURA SCORE của máy",
                      "en": "BENCHMARK — measure your SAKURA SCORE"},
    "mn":            {"vi": "NETWORK TEST — đo ping, gợi ý DNS",
                      "en": "NETWORK TEST — ping test, DNS hint"},
    "mm":            {"vi": "LIVE MONITOR — theo dõi real-time + mascot",
                      "en": "LIVE MONITOR — real-time + mascot"},
    "mp":            {"vi": "EXPORT REPORT — báo cáo hệ thống ra .txt",
                      "en": "EXPORT REPORT — system report to .txt"},
    "hd_score":      {"vi": "Score: %d",
                      "en": "Score: %d"},

    # mascot
    "pet_happy":     {"vi": "Máy đang mát rượi — bro cứ yên tâm chơi!",
                      "en": "Machine is cool and breezy — game on!"},
    "pet_work":      {"vi": "CPU đang gồng... mascot đứng ra gánh hộ bro",
                      "en": "CPU is sweating... mascot is carrying for you"},
    "pet_full":      {"vi": "RAM đầy rồi, thử dọn RAM (mục 2 hoặc [A]) nhé",
                      "en": "RAM is full — try cleanup (menu 2 or [A])"},
    "pet_hot":       {"vi": "NÓNG QUÁ!! Đóng app nặng lại giúp mascot với...",
                      "en": "OVERHEATING!! Close heavy apps, please..."},
    "lm_hint":       {"vi": "LIVE MONITOR — tự cập nhật 1.5s/lần. Ctrl+C để quay lại.",
                      "en": "LIVE MONITOR — refreshes every 1.5s. Ctrl+C to go back."},

    # benchmark
    "bm_title":      {"vi": "BENCHMARK — SAKURA SCORE",
                      "en": "BENCHMARK — SAKURA SCORE"},
    "bm_intro":      {"vi": "Đo 3 hạng: CPU (số nguyên tố) + RAM (bandwidth) + Disk (ghi/đọc).\n"
                            "Điểm tổng 0-1000, có XẾP HẠNG + lưu lịch sử vào profile.\n"
                            "Đo mất ~5-10s. Nên đóng app nặng trước khi đo để điểm chuẩn hơn!",
                      "en": "Tests 3 parts: CPU (primes) + RAM (bandwidth) + Disk (write/read).\n"
                            "Total score 0-1000 with RANK, saved to your profile history.\n"
                            "Takes ~5-10s. Close heavy apps first for a fair score!"},
    "bm_q":          {"vi": "Chạy benchmark ngay?",
                      "en": "Run the benchmark now?"},
    "bm_cpu_test":   {"vi": "Đo CPU — đếm số nguyên tố...",
                      "en": "CPU test — counting primes..."},
    "bm_cpu_done":   {"vi": "CPU xong: %d số nguyên tố (~%d p/s)",
                      "en": "CPU done: %d primes (~%d p/s)"},
    "bm_ram_test":   {"vi": "Đo RAM — ghi + copy 48MB x 3 vòng...",
                      "en": "RAM test — fill + copy 48MB x 3 passes..."},
    "bm_ram_done":   {"vi": "RAM xong: ~%d MB/s",
                      "en": "RAM done: ~%d MB/s"},
    "bm_disk_test":  {"vi": "Đo Disk — ghi + đọc file 24MB tạm...",
                      "en": "Disk test — write + read a 24MB temp file..."},
    "bm_disk_done":  {"vi": "Disk xong: ghi ~%d MB/s · đọc ~%d MB/s",
                      "en": "Disk done: write ~%d MB/s · read ~%d MB/s"},
    "bm_disk_sim":   {"vi": "Disk đang SIM (dry-run) — điểm mô phỏng %d/%d MB/s.",
                      "en": "Disk in SIM (dry-run) — simulated %d/%d MB/s."},
    "bm_result_title": {"vi": "KẾT QUẢ — SAKURA SCORE",
                        "en": "RESULT — SAKURA SCORE"},
    "bm_total":      {"vi": "TỔNG ĐIỂM",
                      "en": "TOTAL SCORE"},
    "bm_rank":       {"vi": "XẾP HẠNG",
                      "en": "RANK"},
    "bm_rank_bronze": {"vi": "ĐỒNG — máy cũ nhưng còn chiến được",
                       "en": "BRONZE — old but still fighting"},
    "bm_rank_silver": {"vi": "BẠC — ổn cho việc + game nhẹ",
                       "en": "SILVER — fine for work + light games"},
    "bm_rank_gold":  {"vi": "VÀNG — máy khung, gì cũng chơi được",
                      "en": "GOLD — solid rig, runs everything"},
    "bm_rank_platinum": {"vi": "BẠCH KIM — cấu hình mạnh rõ",
                         "en": "PLATINUM — clearly strong build"},
    "bm_rank_diamond": {"vi": "KIM CƯƠNG — cục chiến thần!",
                        "en": "DIAMOND — an absolute beast!"},
    "bm_rank_legend": {"vi": "HUYỀN THOẠI SAKURA ❀ — cày mật hay sao vậy bro?!",
                       "en": "SAKURA LEGEND ❀ — are you mining or gaming, bro?!"},
    "bm_saved":      {"vi": "Đã lưu điểm vào lịch sử profile (tối đa 10 lần gần nhất).",
                      "en": "Score saved to profile history (last 10 kept)."},
    "bm_hist_title": {"vi": "LỊCH SỬ BENCHMARK",
                      "en": "BENCHMARK HISTORY"},
    "bm_hist_line":  {"vi": "score %4d · cpu %3d · ram %3d · disk %3d · %s",
                      "en": "score %4d · cpu %3d · ram %3d · disk %3d · %s"},
    "bm_tip":        {"vi": "Mẹo: chạy lại sau khi dọn dẹp/[A] để xem máy nhanh hơn bao nhiêu!",
                      "en": "Tip: re-run after cleanup/[A] to see how much faster it got!"},

    # network test
    "nt_title":      {"vi": "NETWORK TEST — đo ping",
                      "en": "NETWORK TEST — ping check"},
    "nt_intro":      {"vi": "Ping 4 lần tới 6 máy chủ DNS / web phổ biến.\n"
                            "Ping thấp = chơi game / gọi video mượt. Gợi ý DNS tốt nhất ở cuối.",
                      "en": "Pings 4 times to 6 popular DNS / web servers.\n"
                            "Low ping = smooth gaming / calls. Best-DNS hint at the end."},
    "nt_col_host":   {"vi": "Máy chủ",
                      "en": "Host"},
    "nt_col_avg":    {"vi": "TB",
                      "en": "AVG"},
    "nt_col_min":    {"vi": "Min",
                      "en": "MIN"},
    "nt_col_max":    {"vi": "Max",
                      "en": "MAX"},
    "nt_col_loss":   {"vi": "Mất",
                      "en": "LOSS"},
    "nt_best":       {"vi": "DNS nhanh nhất với máy bro: %s — vào mục 5 > DNS để đổi.",
                      "en": "Fastest DNS for your machine: %s — change it in menu 5 > DNS."},
    "nt_good":       {"vi": "Ping SIÊU nhẹ — cày game ranked tự tin thôi bro!",
                      "en": "SUPER low ping — ranked games with confidence!"},
    "nt_ok":         {"vi": "Ping ổn — chơi ổn, lag nhẹ khi mạng tải nhiều.",
                      "en": "OK ping — playable, may hiccup when network is busy."},
    "nt_bad":        {"vi": "Ping cao — xem phim được, ranked thì cân nhắc nhé...",
                      "en": "High ping — fine for video, think twice for ranked..."},
    "nt_dns_hint":   {"vi": "(đổi DNS: menu 5 App Optimizer > DNS)",
                      "en": "(change DNS: menu 5 App Optimizer > DNS)"},
    "nt_sim_note":   {"vi": "Mạng không đo được ở môi trường này — đang hiện số MÔ PHỎNG.",
                      "en": "Network not measurable here — showing SIMULATED numbers."},

    # report
    "rp_intro":      {"vi": "Tổng hợp toàn bộ thông tin máy + tweak + benchmark + log lệnh...",
                      "en": "Collecting machine info + tweaks + benchmark + command log..."},
    "rp_ok":         {"vi": "Đã xuất report: %s",
                      "en": "Report exported: %s"},
    "rp_fail":       {"vi": "Không ghi được file report (thử lại hoặc kiểm tra quyền).",
                      "en": "Could not write the report file (check permissions)."},

    # auto-optimize
    "ao_warn":       {"vi": "AUTO-OPTIMIZE sẽ TỰ ĐỘNG chạy các việc sau:\n"
                            "  1. Giải phóng RAM (EmptyWorkingSet toàn tiến trình)\n"
                            "  2. Dọn dẹp AN TOÀN: Temp user + Temp Windows + Update cache + Thumbnails\n"
                            "  3. Áp TOÀN BỘ tweak mức NGUY HIỂM THẤP chưa bật (power plan,\n"
                            "     Game DVR, tốc độ menu, chuột/bàn phím, Game Mode...)\n"
                            "KHÔNG đụng: Recycle Bin, Prefetch, file cá nhân, tweak rủi ro cao.\n"
                            "App đang mở có thể giật nhẹ lúc dọn RAM. Nên tạo backup (mục 9) trước!",
                      "en": "AUTO-OPTIMIZE will AUTOMATICALLY do:\n"
                            "  1. Free RAM (EmptyWorkingSet on all processes)\n"
                            "  2. SAFE cleanup: Temp user + Temp Windows + Update cache + Thumbnails\n"
                            "  3. Apply ALL low-risk tweaks not yet active (power plan,\n"
                            "     Game DVR, menu speed, mouse/keys, Game Mode...)\n"
                            "NEVER touches: Recycle Bin, Prefetch, personal files, high-risk tweaks.\n"
                            "Open apps may stutter while RAM is freed. Make a backup (menu 9) first!"},
    "ao_plan_title": {"vi": "KẾ HOẠCH SẼ CHẠY",
                      "en": "PLAN TO RUN"},
    "ao_plan_disk":  {"vi": "Dọn dẹp: %d mục (~%s)",
                      "en": "Cleanup: %d targets (~%s)"},
    "ao_plan_tw":    {"vi": "Tweak mức thấp sẽ áp (%d):",
                      "en": "Low-risk tweaks to apply (%d):"},
    "ao_admin_note": {"vi": "Chưa có quyền Admin — một số tweak hệ thống có thể bị từ chối.",
                      "en": "No Admin rights — some system tweaks may be rejected."},
    "ao_q":          {"vi": "Chạy AUTO-OPTIMIZE ngay?",
                      "en": "Run AUTO-OPTIMIZE now?"},
    "ao_none":       {"vi": "Không có gì để tối ưu — máy bro đã sạch bong!",
                      "en": "Nothing to optimize — your machine is squeaky clean!"},
    "ao_step1":      {"vi": "GIẢI PHÓNG RAM",
                      "en": "FREEING RAM"},
    "ao_step2":      {"vi": "DỌN DISK AN TOÀN",
                      "en": "SAFE DISK CLEANUP"},
    "ao_step3":      {"vi": "ÁP TWEAK MỨC THẤP",
                      "en": "APPLYING LOW-RISK TWEAKS"},
    "ao_freed_disk": {"vi": "Disk giải phóng: %s (%d lỗi bỏ qua)",
                      "en": "Disk freed: %s (%d errors skipped)"},
    "ao_ram_line":   {"vi": "RAM giải phóng: %s",
                      "en": "RAM freed: %s"},
    "ao_tweaks_n":   {"vi": "Tweak đã áp: %d (revert nhanh bằng phím R)",
                      "en": "Tweaks applied: %d (quick revert with key R)"},
    "ao_done_title": {"vi": "★ AUTO-OPTIMIZE HOÀN TẤT ★",
                      "en": "★ AUTO-OPTIMIZE COMPLETE ★"},
    "ao_bye":        {"vi": "Mascot chốt đơn: %s",
                      "en": "Mascot verdict: %s"},

    # quick clean (CLI)
    "qc_q":          {"vi": "Dọn RAM + mục an toàn (~%s)?",
                      "en": "Clean RAM + safe targets (~%s)?"},
    "qc_done_title": {"vi": "DỌN NHANH XONG",
                      "en": "QUICK CLEAN DONE"},

    # changelog + update
    "ch_hint":       {"vi": "Revert nhanh mọi tweak = phím R ở menu chính.",
                      "en": "Quick-revert all tweaks = key R on the main menu."},
    "se_9":          {"vi": "Xem CHANGELOG (cái mới từng bản)",
                      "en": "View CHANGELOG (what's new)"},
    "se_10":         {"vi": "Kiểm tra update (GitHub Releases)",
                      "en": "Check for updates (GitHub Releases)"},
    "up_check":      {"vi": "Đang hỏi GitHub Releases...",
                      "en": "Asking GitHub Releases..."},
    "up_new_title":  {"vi": "★ CÓ BẢN MỚI: %s ★",
                      "en": "★ NEW VERSION: %s ★"},
    "up_see":        {"vi": "Tải bản mới ở trang Releases của repo.",
                      "en": "Grab the new build from the repo's Releases page."},
    "up_uptodate":   {"vi": "Đang dùng bản mới nhất (%s) — bro đã ở tương lai!",
                      "en": "You're on the latest (%s) — already living in the future!"},
    "up_dev":        {"vi": "Bản của bro (%s) mới hơn bản phát hành (%s) — bản dev à?",
                      "en": "Your build (%s) is newer than the release (%s) — dev build?"},
    "up_offline":    {"vi": "Không kết nối được GitHub (offline? chặn mạng?) — bỏ qua.",
                      "en": "Cannot reach GitHub (offline? blocked?) — skipping."},
}


def tr(key, **kw):
    s = T.get(key, {})
    val = s.get(LANG) or s.get("vi") or key
    try:
        return val % kw if kw else val
    except (TypeError, ValueError):
        return val


def trl(key):
    """tr() trả về list dòng (đã cắt \n)."""
    return tr(key).split("\n")


def set_language_flow():
    """Hỏi ngôn ngữ cho người mới (anh / việt)."""
    p()
    box(tr("ob_lang_q"), ["   1. Tiếng Việt", "   2. English"], rgb=ACCENT, width=44)
    while True:
        a = ask("   " + cute("❯") + " ")
        if a in ("1", "vi", "v", "tieng viet", "việt"):
            set_lang("vi")
            break
        if a in ("2", "en", "e", "english", "anh"):
            set_lang("en")
            break
        pw(C_YEL, "   1 / 2 ?")
    pw(C_GRN, "   ✔ " + tr("ob_lang_saved"))


def onboarding():
    """Intro 4 trang cho NGƯỜI MỚI: giới thiệu -> cảnh báo -> hướng dẫn -> phím mới."""
    p()
    for key, ttl in (("ob_p1", "ob_p1_title"), ("ob_p2", "ob_p2_title"),
                     ("ob_p3", "ob_p3_title"), ("ob_p4", "ob_p4_title")):
        p()
        if key == "ob_p2":
            box(tr(ttl), trl(key), rgb=C_RED, width=62)
        else:
            box(tr(ttl), trl(key), rgb=ACCENT, width=62)
        try:
            ask(S_DIM + "  " + tr("press_enter") + S_R)
        except (MenuQuit, KeyboardInterrupt):
            p()
            return False   # bỏ qua phần còn lại
    return True


# ==================================================================== #
# 1. TỔNG QUAN — Dashboard CPU / RAM / Disk
# ==================================================================== #
class MemInfo:
    def __init__(self, total, avail):
        self.total = total
        self.avail = avail

    @property
    def used(self):
        return max(0, self.total - self.avail)

    @property
    def pct(self):
        return 100.0 * self.used / max(1, self.total)


def mem_info():
    if psutil:
        vm = psutil.virtual_memory()
        return MemInfo(vm.total, vm.available)
    if IS_WIN:
        try:
            class MEX(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong),
                            ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong),
                            ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong),
                            ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong),
                            ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = MEX()
            m.dwLength = ctypes.sizeof(MEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return MemInfo(m.ullTotalPhys, m.ullAvailPhys)
        except Exception:
            pass
    try:
        with open("/proc/meminfo") as f:
            d = {}
            for ln in f:
                k, v = ln.split(":")
                d[k.strip()] = int(v.strip().split()[0]) * 1024
        return MemInfo(d["MemTotal"], d["MemAvailable"])
    except Exception:
        return MemInfo(0, 0)


def cpu_pct():
    if psutil:
        psutil.cpu_percent(interval=None)   # warm-up
        time.sleep(0.15)
        return psutil.cpu_percent(interval=None)
    if IS_WIN:
        rc, out, _ = ps_read(
            "Get-CimInstance Win32_Processor | "
            "Select-Object -First 1 -ExpandProperty LoadPercentage")
        try:
            return float(out.strip())
        except Exception:
            return 0.0
    try:
        la = os.getloadavg()
        ncpu = os.cpu_count() or 1
        return min(100.0, la[0] * 100.0 / ncpu)
    except Exception:
        return 0.0


def disk_list():
    out = []
    if psutil:
        try:
            for part in psutil.disk_partitions(all=False):
                if "cdrom" in part.opts or part.fstype == "":
                    continue
                try:
                    u = psutil.disk_usage(part.mountpoint)
                    out.append((part.device, u.total, u.used, u.free))
                except Exception:
                    pass
            if out:
                return out
        except Exception:
            pass
    if IS_WIN:
        import string
        for ch in string.ascii_uppercase:
            drv = "%s:\\" % ch
            if os.path.exists(drv):
                try:
                    u = shutil.disk_usage(drv)
                    out.append((drv, u.total, u.used, u.free))
                except Exception:
                    pass
    else:
        try:
            u = shutil.disk_usage("/")
            out.append(("/", u.total, u.used, u.free))
        except Exception:
            pass
    return out


def boot_time():
    if psutil:
        try:
            return psutil.boot_time()
        except Exception:
            pass
    if IS_WIN:
        rc, out, _ = ps_read("(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToString('u')")
        try:
            return datetime.strptime(out.strip().split(".")[0], "%Y-%m-%d %H:%M:%S").timestamp()
        except Exception:
            return 0
    try:
        with open("/proc/uptime") as f:
            return time.time() - float(f.read().split()[0])
    except Exception:
        return 0


def top_procs(n=5):
    rows = []
    if psutil:
        try:
            for pr in psutil.process_iter(["pid", "name", "memory_info"]):
                try:
                    mi = pr.info["memory_info"]
                    rows.append((int(pr.info["pid"]),
                                 str(pr.info["name"])[:24],
                                 mi.rss if mi else 0))
                except Exception:
                    pass
            rows.sort(key=lambda r: -r[2])
            return rows[:n]
        except Exception:
            return []
    if IS_WIN:
        rc, out, _ = run_read(["tasklist", "/fo", "csv", "/nh"])
        for ln in out.splitlines()[:n + 10]:
            parts = [x.strip('"') for x in ln.split('","')]
            if len(parts) >= 4 and parts[1].replace(",", "").isdigit():
                try:
                    mem_kb = int(parts[3].replace(" K", "").replace("K", "").replace(",", "").strip() or 0)
                    rows.append((int(parts[1]), parts[0][:24], mem_kb * 1024))
                except Exception:
                    pass
        rows.sort(key=lambda r: -r[2])
        return rows[:n]
    rc, out, _ = run_read(["ps", "-eo", "pid,comm,rss", "--sort=-rss"])
    for ln in out.splitlines()[1:n + 1]:
        parts = ln.split(None, 2)
        if len(parts) == 3 and parts[0].isdigit():
            rows.append((int(parts[0]), parts[1][:24], int(parts[2]) * 1024))
    return rows


def gauge(pct, width=24):
    pct = max(0.0, min(100.0, pct))
    filled = int(round(pct / 100.0 * width))
    if pct > 0 and filled == 0:
        filled = 1
    bar = cute("█") * filled + cute("░") * (width - filled)
    rgb = C_GRN if pct < 60 else (C_YEL if pct < 85 else C_RED)
    return col(rgb) + "[" + bar + "]" + S_R


def render_dashboard():
    cp = cpu_pct()
    m = mem_info()
    up = int(time.time() - boot_time()) if boot_time() else 0
    hh, rem = divmod(up, 3600)
    mm, _ss = divmod(rem, 60)
    lines = []
    lines.append("%s %s %3.0f%%" % (pad(tr("dash_cpu"), 6), gauge(cp), cp))
    if m.total:
        lines.append("%s %s %3.0f%%  %s / %s" %
                     (pad(tr("dash_ram"), 6), gauge(m.pct), m.pct,
                      human(m.used), human(m.total)))
    for dev, total, used, free in disk_list()[:4]:
        pct = 100.0 * used / max(1, total) if total else 0
        lines.append("%s %s %3.0f%%  %s / %s" %
                     (pad(tr("dash_disk") + " " + dev.replace("\\", ""), 6),
                      gauge(pct), pct, human(used), human(total)))
    lines.append(S_DIM + "%s %dh%02dm · %s %s · %s" %
                 (tr("dash_uptime"), hh, mm, tr("dash_host"),
                  platform.node() or "?", platform.system() or "?") + S_R)
    tp = top_procs(5)
    if tp:
        lines.append(S_DIM + tr("dash_top") + ": " +
                     " · ".join("%s %s" % (nm, human(sz)) for _pid, nm, sz in tp) + S_R)
    box(tr("dash_title"), lines, rgb=ACCENT, width=62)


def dashboard():
    render_dashboard()
    try:
        a = ask(S_DIM + "  " + tr("dash_live_q") + S_R)
    except KeyboardInterrupt:
        p()
        return
    if a.lower() in ("y", "yes", "co", "c"):
        try:
            while True:
                clear()
                banner()
                render_dashboard()
                pw(C_GRY, S_DIM + "  Ctrl+C = " + tr("ctrlc_back") + S_R)
                time.sleep(2)
        except KeyboardInterrupt:
            p()


# ==================================================================== #
# 2. DỌN DẸP — Disk + RAM CÙNG LÚC
# ==================================================================== #
def win_temp_dirs():
    d = []
    for env in ("TEMP", "TMP"):
        v = os.environ.get(env)
        if v and os.path.isdir(v):
            d.append(("Temp user", v))
    wt = r"C:\Windows\Temp"
    if os.path.isdir(wt):
        d.append(("Temp Windows", wt))
    return d


def cleanup_targets():
    """Trả về list (tên, đường dẫn, ghi chú cảnh báo)."""
    t = []
    if IS_WIN:
        t += [(nm, pth, "") for nm, pth in win_temp_dirs()]
        t.append(("Prefetch", r"C:\Windows\Prefetch", tr("cl_prefetch")))
        t.append(("Update cache", r"C:\Windows\SoftwareDistribution\Download", tr("cl_wucache")))
        t.append(("Thumbnails", os.path.join(os.environ.get("LOCALAPPDATA", ""),
                                             "Microsoft", "Windows", "Explorer"), ""))
        t.append(("Recycle Bin", "RECYCLEBIN", tr("cl_rb")))
        la = os.environ.get("LOCALAPPDATA", "")
        for nm, pth in (("Chrome cache", os.path.join(la, "Google", "Chrome", "User Data",
                                                       "Default", "Cache")),
                        ("Edge cache", os.path.join(la, "Microsoft", "Edge", "User Data",
                                                    "Default", "Cache")),
                        ("Firefox cache", os.path.join(os.environ.get("LOCALAPPDATA", ""),
                                                       "Mozilla", "Firefox", "Profiles"))):
            if pth and os.path.isdir(pth):
                t.append((nm, pth, tr("cl_browsers")))
    else:
        for nm, pth, _note in (("tmp", "/tmp/sakura-demo", ""), ("var tmp", "/var/tmp", "")):
            if os.path.isdir(pth):
                t.append((nm, pth, ""))
    return t


def dir_size(path):
    total, cnt = 0, 0
    for root, _dirs, files in os.walk(path, onerror=lambda e: None):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
                cnt += 1
            except Exception:
                pass
    return total, cnt


def delete_contents(path):
    """Xóa NỘI DUNG trong path (giữ nguyên thư mục gốc). Trả (bytes xóa, số lỗi)."""
    freed, errs = 0, 0
    if DRY_RUN:
        sz, cnt = dir_size(path) if os.path.isdir(path) else (0, 0)
        sim_line("del-rf %s  (%s)" % (path, human(sz)))
        return sz, 0
    try:
        for entry in os.listdir(path):
            full = os.path.join(path, entry)
            try:
                if os.path.isfile(full) or os.path.islink(full):
                    freed += os.path.getsize(full)
                    os.remove(full)
                elif os.path.isdir(full):
                    freed += dir_size(full)[0]
                    shutil.rmtree(full, ignore_errors=True)
            except Exception:
                errs += 1
    except Exception:
        errs += 1
    return freed, errs


def scan_cleanup(show=True):
    tgts = cleanup_targets()
    rows, total, files = [], 0, 0
    for nm, pth, note in tgts:
        if pth == "RECYCLEBIN":
            rows.append((nm, "RECYCLEBIN", 0, 0, note))
            continue
        if pth and os.path.isdir(pth):
            sz, cnt = dir_size(pth)
            rows.append((nm, pth, sz, cnt, note))
            total += sz
            files += cnt
    if show:
        p()
        lines = []
        for i, (nm, pth, sz, cnt, note) in enumerate(rows, 1):
            lines.append("%2d. %-14s %10s  %s" % (i, nm, human(sz), pth))
            if note:
                lines.append(S_DIM + "      " + note + S_R)
        box(tr("cl_targets"), lines, rgb=ACCENT, width=66)
        pw(C_PINK_L, "  Σ " + tr("cl_found") % (human(total), files))
    return rows, total


def do_cleanup_disk(rows_pick):
    total_freed, errs_sum = 0, 0
    for nm, pth, _sz, _cnt, _note in rows_pick:
        pw(C_PINK_M, "  " + cute("❀") + " " + tr("cl_cleaning") % nm)
        if pth == "RECYCLEBIN":
            if DRY_RUN:
                sim_line("PowerShell Clear-RecycleBin -Force")
            else:
                rc, _o, _e = ps("Clear-RecycleBin -Force -ErrorAction SilentlyContinue")
            continue
        if not pth or not os.path.isdir(pth):
            continue
        freed, errs = delete_contents(pth)
        total_freed += freed
        errs_sum += errs
    return total_freed, errs_sum


def do_ram_free():
    """Giải phóng RAM: Windows EmptyWorkingSet toàn tiến trình; Linux drop caches."""
    before = mem_info()
    if DRY_RUN:
        sim_line("EmptyWorkingSet(all processes)")
        return before.avail, before.avail + 512 * 1024 * 1024, 0
    if IS_WIN:
        try:
            k32 = ctypes.windll.kernel32
            psapi = ctypes.windll.psapi
            arr = (ctypes.c_ulong * 8192)()
            cb = ctypes.c_ulong()
            psapi.EnumProcesses(arr, ctypes.sizeof(arr), ctypes.byref(cb))
            n = min(cb.value // ctypes.sizeof(ctypes.c_ulong), 8192)
            me, cnt = os.getpid(), 0
            PROCESS_SET_QUOTA = 0x0100
            PROCESS_QUERY_INFORMATION = 0x0400
            for i in range(n):
                pid = arr[i]
                if pid in (0, me):
                    continue
                h = k32.OpenProcess(PROCESS_SET_QUOTA | PROCESS_QUERY_INFORMATION, False, pid)
                if h:
                    psapi.EmptyWorkingSet(h)
                    k32.CloseHandle(h)
                    cnt += 1
            time.sleep(1.0)
            after = mem_info()
            ok(tr("cl_ram_how") % cnt)
            return before.avail, after.avail, cnt
        except Exception as e:
            err(str(e))
            return before.avail, before.avail, 0
    if os.geteuid() == 0:
        run(["sync"])
        try:
            with open("/proc/sys/vm/drop_caches", "w") as f:
                f.write("3\n")
            after = mem_info()
            return before.avail, after.avail, 0
        except Exception:
            return before.avail, before.avail, 0
    warn(tr("cl_ram_linux"))
    return before.avail, before.avail, 0


def cleanup_menu():
    p()
    box(tr("cl_title"),
        trl("sim_mode_note") if DRY_RUN else trl("need_win"),
        rgb=ACCENT, width=62)
    if not IS_WIN and not DRY_RUN:
        return
    if IS_WIN and not is_admin():
        warn(tr("cl_noadmin"))
    rows, _total = scan_cleanup()
    p()
    try:
        pick = ask("  " + tr("cl_pick") + " " + cute("❯") + " ")
    except KeyboardInterrupt:
        p()
        return
    if not pick.strip():
        chosen = rows
    elif pick.strip() == "0":
        info(tr("cancelled"))
        return
    else:
        idx = set()
        for tok in re.split(r"[,\s]+", pick):
            if tok.isdigit() and 1 <= int(tok) <= len(rows):
                idx.add(int(tok) - 1)
        if not idx:
            err(tr("invalid"))
            pause()
            return
        chosen = [rows[i] for i in sorted(idx)]
    if not chosen:
        info(tr("none_yet"))
        return
    if not confirm(tr("cl_del_warn")):
        info(tr("cancelled"))
        return
    freed, errs = do_cleanup_disk(chosen)
    pw(C_PINK_M, "  " + tr("cl_freeing"))
    b_free, a_free, cnt = do_ram_free()
    p()
    lines = [
        tr("cl_del_done") % (human(freed), errs),
        tr("cl_ram_before") + ": " + human(b_free),
        tr("cl_ram_after") + ": " + human(a_free),
        tr("cl_ram_freed") % human(max(0, a_free - b_free)) + (" (%d procs)" % cnt if cnt else ""),
    ]
    box(tr("done"), lines, rgb=C_GRN, width=62)


# ==================================================================== #
# 3 & 4. GAMING MODE + TINH CHỈNH — engine tweak chung
# ==================================================================== #
# Step: ("reg", key, name, value, type) | ("regdel", key, name)
#       ("ps", script) | ("cmd", [..]) | ("act", "ram")
def _t(id_, cat, risk, vi_n, en_n, vi_d, en_d, apply, revert, keys=None):
    return {"id": id_, "cat": cat, "risk": risk,
            "name": {"vi": vi_n, "en": en_n},
            "desc": {"vi": vi_d, "en": en_d},
            "apply": apply, "revert": revert, "keys": keys or []}


K_GCS    = r"HKCU\System\GameConfigStore"
K_GDVR   = r"HKCU\Software\Microsoft\Windows\CurrentVersion\GameDVR"
K_GDVR_P = r"HKLM\SOFTWARE\Policies\Microsoft\Windows\GameDVR"
K_GPU    = r"HKLM\SYSTEM\CurrentControlSet\Control\GraphicsDrivers"
K_PRIO   = r"HKLM\SYSTEM\CurrentControlSet\Control\PriorityControl"
K_MMSP   = r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile"
K_MMSPG  = K_MMSP + r"\Tasks\Games"
K_TCPIP  = r"HKLM\SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces"
K_VFX    = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects"
K_CDM    = r"HKCU\Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager"
K_ADV    = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced"
K_DESK   = r"HKCU\Control Panel\Desktop"
K_WSRCH  = r"HKLM\SOFTWARE\Policies\Microsoft\Windows\Windows Search"
K_DC     = r"HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection"
K_THEMES = r"HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize"
K_RUN    = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Run"
K_RUN_L  = r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run"
K_LAYERS = r"HKCU\Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers"
K_MOUSE  = r"HKCU\Control Panel\Mouse"
K_KB     = r"HKCU\Control Panel\Keyboard"
K_BGA    = r"HKCU\Software\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications"
K_APPIV  = r"HKLM\SOFTWARE\Policies\Microsoft\Windows\AppPrivacy"
K_EXPPOL = r"HKCU\SOFTWARE\Policies\Microsoft\Windows\Explorer"
K_ADVID  = r"HKCU\Software\Microsoft\Windows\CurrentVersion\AdvertisingInfo"
K_PRIV   = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Privacy"
K_SYSPOL = r"HKLM\SOFTWARE\Policies\Microsoft\Windows\System"
K_GAMEBAR = r"HKCU\Software\Microsoft\GameBar"

TWEAKS = [
    # ---------------- GAMING ----------------
    _t("g1", "gaming", "low",
       "Power plan Hiệu năng cao", "High Performance power plan",
       "Chuyển sang power plan High Performance (revert về Balanced).",
       "Switch to High Performance plan (reverts to Balanced).",
       [("cmd", ["powercfg", "/setactive", "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"])],
       [("cmd", ["powercfg", "/setactive", "381b4222-f694-41f0-9685-ff5bb260df2e"])]),
    _t("g2", "gaming", "low",
       "Tắt Game DVR / Game Bar", "Disable Game DVR / Game Bar",
       "Tắt ghi hình nền + overlay Game Bar để tăng FPS (revert bật lại).",
       "Disable background recording + Game Bar overlay for FPS (revertable).",
       [("reg", K_GCS, "GameDVR_Enabled", 0, "REG_DWORD"),
        ("reg", K_GDVR, "AppCaptureEnabled", 0, "REG_DWORD"),
        ("reg", K_GDVR_P, "AllowGameDVR", 0, "REG_DWORD")],
       [("reg", K_GCS, "GameDVR_Enabled", 1, "REG_DWORD"),
        ("reg", K_GDVR, "AppCaptureEnabled", 1, "REG_DWORD"),
        ("regdel", K_GDVR_P, "AllowGameDVR")],
       [K_GCS, K_GDVR, K_GDVR_P]),
    _t("g3", "gaming", "med",
       "Bật HAGS (GPU scheduling)", "Enable HAGS (GPU scheduling)",
       "Hardware-Accelerated GPU Scheduling (cần VGA hỗ trợ, restart để ăn).",
       "Hardware-Accelerated GPU Scheduling (needs supported GPU, reboot).",
       [("reg", K_GPU, "HwSchMode", 2, "REG_DWORD")],
       [("reg", K_GPU, "HwSchMode", 1, "REG_DWORD")],
       [K_GPU]),
    _t("g5", "gaming", "med",
       "Ưu tiên CPU cho game", "CPU priority for games",
       "Win32PrioritySeparation=38 (0x26) — game chiếm ưu thế foreground.",
       "Win32PrioritySeparation=38 (0x26) — foreground boost for games.",
       [("reg", K_PRIO, "Win32PrioritySeparation", 38, "REG_DWORD")],
       [("reg", K_PRIO, "Win32PrioritySeparation", 2, "REG_DWORD")],
       [K_PRIO]),
    _t("g6", "gaming", "med",
       "Giảm độ trễ mạng (Nagle + throttling)", "Network latency (Nagle + throttling)",
       "TcpAckFrequency=1, TCPNoDelay=1 mọi card mạng + NetworkThrottlingIndex "
       "0xFFFFFFFF + SystemResponsiveness=0.",
       "TcpAckFrequency=1, TCPNoDelay=1 on all interfaces + NetworkThrottlingIndex "
       "0xFFFFFFFF + SystemResponsiveness=0.",
       [("ps", "$g='HKLM:\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters\\Interfaces';"
              "Get-ChildItem $g | ForEach-Object { Set-ItemProperty $_.PSPath -Name TcpAckFrequency -Value 1 -Type DWord -ErrorAction SilentlyContinue;"
              " Set-ItemProperty $_.PSPath -Name TCPNoDelay -Value 1 -Type DWord -ErrorAction SilentlyContinue }"),
        ("reg", K_MMSP, "NetworkThrottlingIndex", 4294967295, "REG_DWORD"),
        ("reg", K_MMSP, "SystemResponsiveness", 0, "REG_DWORD")],
       [("ps", "$g='HKLM:\\SYSTEM\\CurrentControlSet\\Services\\Tcpip\\Parameters\\Interfaces';"
              "Get-ChildItem $g | ForEach-Object { Remove-ItemProperty $_.PSPath -Name TcpAckFrequency -ErrorAction SilentlyContinue;"
              " Remove-ItemProperty $_.PSPath -Name TCPNoDelay -ErrorAction SilentlyContinue }"),
        ("reg", K_MMSP, "NetworkThrottlingIndex", 10, "REG_DWORD"),
        ("reg", K_MMSP, "SystemResponsiveness", 20, "REG_DWORD")],
       [K_MMSP, K_TCPIP]),
    _t("g7", "gaming", "low",
       "Ưu tiên GPU/CPU task Games", "GPU/CPU priority for Games task",
       "SystemProfile\\Tasks\\Games: GPU Priority 8, Priority 6, High.",
       "SystemProfile\\Tasks\\Games: GPU Priority 8, Priority 6, High.",
       [("ps", "$k='HKLM:\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games';"
              "Set-ItemProperty $k -Name 'GPU Priority' -Value 8 -Type DWord;"
              " Set-ItemProperty $k -Name Priority -Value 6 -Type DWord;"
              " Set-ItemProperty $k -Name 'Scheduling Category' -Value High;"
              " Set-ItemProperty $k -Name 'SFIO Priority' -Value High")],
       [("ps", "$k='HKLM:\\SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Multimedia\\SystemProfile\\Tasks\\Games';"
              "Set-ItemProperty $k -Name 'GPU Priority' -Value 8 -Type DWord -ErrorAction SilentlyContinue;"
              " Set-ItemProperty $k -Name Priority -Value 2 -Type DWord -ErrorAction SilentlyContinue;"
              " Set-ItemProperty $k -Name 'Scheduling Category' -Value Medium -ErrorAction SilentlyContinue;"
              " Set-ItemProperty $k -Name 'SFIO Priority' -Value Normal -ErrorAction SilentlyContinue")],
       [K_MMSPG]),
    _t("g8", "gaming", "low",
       "Visual effects = hiệu năng", "Visual effects = performance",
       "Đặt VisualFxSetting=2 (best performance) — bớt hiệu ứng mượt cho FPS.",
       "VisualFxSetting=2 (best performance) — fewer effects for FPS.",
       [("reg", K_VFX, "VisualFxSetting", 2, "REG_DWORD")],
       [("reg", K_VFX, "VisualFxSetting", 0, "REG_DWORD")],
       [K_VFX]),
    _t("g9", "gaming", "low",
       "Dọn RAM nhanh", "Quick RAM clean",
       "Gọi EmptyWorkingSet toàn tiến trình — RAM trống ngay trước khi vào game.",
       "EmptyWorkingSet on all processes — frees RAM before launching.",
       [("act", "ram")], []),
    _t("g10", "gaming", "high",
       "Tắt tạm Windows Update", "Temporarily disable Windows Update",
       "Dừng + disable wuauserv trong phiên chơi (revert để bật lại).",
       "Stop + disable wuauserv during the session (revert re-enables).",
       [("ps", "Stop-Service wuauserv -Force -ErrorAction SilentlyContinue;"
              " Set-Service wuauserv -StartupType Disabled -ErrorAction SilentlyContinue")],
       [("ps", "Set-Service wuauserv -StartupType Manual -ErrorAction SilentlyContinue;"
              " Start-Service wuauserv -ErrorAction SilentlyContinue")]),

    # ---------------- SYSTEM TWEAKS ----------------
    _t("s1", "system", "med",
       "Tắt Telemetry", "Disable telemetry",
       "Disable DiagTrack + dmwappushservice, AllowTelemetry=0.",
       "Disable DiagTrack + dmwappushservice, AllowTelemetry=0.",
       [("ps", "Stop-Service DiagTrack -Force -ErrorAction SilentlyContinue;"
              " Set-Service DiagTrack -StartupType Disabled -ErrorAction SilentlyContinue;"
              " Set-Service dmwappushservice -StartupType Disabled -ErrorAction SilentlyContinue"),
        ("reg", K_DC, "AllowTelemetry", 0, "REG_DWORD")],
       [("regdel", K_DC, "AllowTelemetry"),
        ("ps", "Set-Service DiagTrack -StartupType Automatic -ErrorAction SilentlyContinue;"
               " Set-Service dmwappushservice -StartupType Manual -ErrorAction SilentlyContinue;"
               " Start-Service DiagTrack -ErrorAction SilentlyContinue")],
       [K_DC]),
    _t("s2", "system", "low",
       "Tắt quảng cáo / gợi ý Start", "Disable Start ads / suggestions",
       "Tắt suggested apps, tips, silent install app trong Start.",
       "Turn off suggested apps, tips, silent app installs in Start.",
       [("reg", K_CDM, "SubscribedContent-338388Enabled", 0, "REG_DWORD"),
        ("reg", K_CDM, "SubscribedContent-338389Enabled", 0, "REG_DWORD"),
        ("reg", K_CDM, "SubscribedContent-353698Enabled", 0, "REG_DWORD"),
        ("reg", K_CDM, "SystemPaneSuggestionsEnabled", 0, "REG_DWORD"),
        ("reg", K_CDM, "SilentInstalledAppsEnabled", 0, "REG_DWORD")],
       [("reg", K_CDM, "SubscribedContent-338388Enabled", 1, "REG_DWORD"),
        ("reg", K_CDM, "SubscribedContent-338389Enabled", 1, "REG_DWORD"),
        ("reg", K_CDM, "SubscribedContent-353698Enabled", 1, "REG_DWORD"),
        ("reg", K_CDM, "SystemPaneSuggestionsEnabled", 1, "REG_DWORD"),
        ("regdel", K_CDM, "SilentInstalledAppsEnabled")],
       [K_CDM]),
    _t("s3", "system", "low",
       "Hiện đuôi file + file ẩn", "Show file extensions + hidden files",
       "Explorer hiện đầy đủ đuôi file và file ẩn.",
       "Explorer shows extensions and hidden files.",
       [("reg", K_ADV, "HideFileExt", 0, "REG_DWORD"),
        ("reg", K_ADV, "Hidden", 1, "REG_DWORD")],
       [("reg", K_ADV, "HideFileExt", 1, "REG_DWORD"),
        ("reg", K_ADV, "Hidden", 2, "REG_DWORD")],
       [K_ADV]),
    _t("s4", "system", "low",
       "Tăng tốc menu (MenuShowDelay=0)", "Speed up menus (MenuShowDelay=0)",
       "Menu/context menu mở ngay lập tức.",
       "Menus/context menus open instantly.",
       [("reg", K_DESK, "MenuShowDelay", "0", "REG_SZ")],
       [("reg", K_DESK, "MenuShowDelay", "400", "REG_SZ")],
       [K_DESK]),
    _t("s5", "system", "med",
       "Tắt Cortana", "Disable Cortana",
       "Policy AllowCortana=0.",
       "Policy AllowCortana=0.",
       [("reg", K_WSRCH, "AllowCortana", 0, "REG_DWORD")],
       [("regdel", K_WSRCH, "AllowCortana")],
       [K_WSRCH]),
    _t("s6", "system", "low",
       "Tắt OneDrive autostart", "Disable OneDrive autostart",
       "Xóa entry Run của OneDrive (không gỡ app).",
       "Remove OneDrive Run entry (does not uninstall).",
       [("regdel", K_RUN, "OneDrive")],
       [("ps", "Set-ItemProperty -Path 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Run' "
              "-Name OneDrive -Value \"$env:LOCALAPPDATA\\Microsoft\\OneDrive\\OneDrive.exe /background\" "
              "-ErrorAction SilentlyContinue")],
       [K_RUN]),
    _t("s7", "system", "med",
       "Tắt Hibernate (giải phóng disk)", "Disable hibernate (frees disk)",
       "powercfg /h off — xóa hiberfil.sys (mất Fast Startup).",
       "powercfg /h off — removes hiberfil.sys (loses Fast Startup).",
       [("cmd", ["powercfg", "/h", "off"])],
       [("cmd", ["powercfg", "/h", "on"])]),
    _t("s9", "system", "low",
       "Tắt transparency", "Disable transparency",
       "Tắt hiệu ứng trong suốt để nhẹ máy.",
       "Turn off transparency effects.",
       [("reg", K_THEMES, "EnableTransparency", 0, "REG_DWORD")],
       [("reg", K_THEMES, "EnableTransparency", 1, "REG_DWORD")],
       [K_THEMES]),
    _t("s8", "system", "low",
       "Chuột + bàn phím phản hồi tức thì", "Instant mouse + keyboard response",
       "MouseHoverTime=10ms, KeyboardDelay=0, KeyboardSpeed=31 — máy tính "
       "phản ứng như được lái trực tiếp.",
       "MouseHoverTime=10ms, KeyboardDelay=0, KeyboardSpeed=31 — snappy "
       "input everywhere.",
       [("reg", K_MOUSE, "MouseHoverTime", "10", "REG_SZ"),
        ("reg", K_KB, "KeyboardDelay", 0, "REG_DWORD"),
        ("reg", K_KB, "KeyboardSpeed", 31, "REG_DWORD")],
       [("reg", K_MOUSE, "MouseHoverTime", "400", "REG_SZ"),
        ("reg", K_KB, "KeyboardDelay", 1, "REG_DWORD"),
        ("reg", K_KB, "KeyboardSpeed", 31, "REG_DWORD")],
       [K_MOUSE, K_KB]),
    _t("s10", "system", "med",
       "Tắt app chạy nền", "Disable background apps",
       "Cấm UWP app chạy nền (GlobalUserDisabled + policy LetAppsRunInBackground) "
       "— đỡ tốn RAM/CPU, app vẫn mở bình thường khi bro bấm vào.",
       "Blocks UWP apps from running in background (GlobalUserDisabled + "
       "LetAppsRunInBackground policy) — saves RAM/CPU, apps still open normally.",
       [("reg", K_BGA, "GlobalUserDisabled", 1, "REG_DWORD"),
        ("reg", K_APPIV, "LetAppsRunInBackground", 2, "REG_DWORD")],
       [("reg", K_BGA, "GlobalUserDisabled", 0, "REG_DWORD"),
        ("regdel", K_APPIV, "LetAppsRunInBackground")],
       [K_BGA, K_APPIV]),
    _t("s11", "system", "low",
       "Tắt Bing Search trong Start", "Disable Bing Search in Start",
       "Search chỉ tìm trong máy, không gửi phím gõ của bro lên Bing.",
       "Start search stays local — what you type is not sent to Bing.",
       [("reg", K_EXPPOL, "DisableSearchBoxSuggestions", 1, "REG_DWORD")],
       [("regdel", K_EXPPOL, "DisableSearchBoxSuggestions")],
       [K_EXPPOL]),
    _t("s12", "system", "med",
       "Privacy++ (Ad ID + Activity History)", "Privacy++ (Ad ID + Activity History)",
       "Tắt Advertising ID, Tailored Experiences, Activity History "
       "(không upload hoạt động lên Microsoft).",
       "Disables Advertising ID, Tailored Experiences, Activity History "
       "(nothing uploaded to Microsoft).",
       [("reg", K_ADVID, "Enabled", 0, "REG_DWORD"),
        ("reg", K_PRIV, "TailoredExperiencesWithDiagnosticDataEnabled", 0, "REG_DWORD"),
        ("reg", K_SYSPOL, "EnableActivityFeed", 0, "REG_DWORD"),
        ("reg", K_SYSPOL, "PublishUserActivities", 0, "REG_DWORD"),
        ("reg", K_SYSPOL, "UploadUserActivities", 0, "REG_DWORD")],
       [("reg", K_ADVID, "Enabled", 1, "REG_DWORD"),
        ("reg", K_PRIV, "TailoredExperiencesWithDiagnosticDataEnabled", 1, "REG_DWORD"),
        ("regdel", K_SYSPOL, "EnableActivityFeed"),
        ("regdel", K_SYSPOL, "PublishUserActivities"),
        ("regdel", K_SYSPOL, "UploadUserActivities")],
       [K_ADVID, K_PRIV, K_SYSPOL]),
    _t("g11", "gaming", "low",
       "Bật Windows Game Mode", "Enable Windows Game Mode",
       "AutoGameModeEnabled=1 — Windows tự ưu tiên tài nguyên cho game.",
       "AutoGameModeEnabled=1 — Windows prioritizes resources for games.",
       [("reg", K_GAMEBAR, "AutoGameModeEnabled", 1, "REG_DWORD"),
        ("reg", K_GAMEBAR, "AllowAutoGameMode", 1, "REG_DWORD")],
       [("reg", K_GAMEBAR, "AutoGameModeEnabled", 0, "REG_DWORD"),
        ("regdel", K_GAMEBAR, "AllowAutoGameMode")],
       [K_GAMEBAR]),
]

TWEAK_BY_ID = {t["id"]: t for t in TWEAKS}


def run_step(step):
    kind = step[0]
    if kind == "reg":
        return reg_add(step[1], step[2], step[3], step[4])
    if kind == "regdel":
        return reg_del(step[1], step[2])
    if kind == "ps":
        return ps(step[1])
    if kind == "cmd":
        return run(step[1])
    if kind == "act" and step[1] == "ram":
        do_ram_free()
        return (0, "", "")
    return (0, "", "")


def tweak_risk_str(risk):
    return {"low": tr("tw_risk_low"), "med": tr("tw_risk_med"),
            "high": tr("tw_risk_high")}.get(risk, risk)


def tweak_menu(cat, title_key):
    items = [t for t in TWEAKS if t["cat"] == cat]
    p()
    active = set(PROFILE.get("tweaks", []))
    lines = []
    for i, t in enumerate(items, 1):
        st = (col(C_GRN) + tr("tw_state_on") + S_R) if t["id"] in active \
            else (S_DIM + tr("tw_state_off") + S_R)
        rk = (col(C_RED) + tweak_risk_str(t["risk"]) + S_R) if t["risk"] == "high" \
            else (col(C_GRY) + tweak_risk_str(t["risk"]) + S_R)
        lines.append("%2d. %-42s %s %s" % (i, pad(t["name"][LANG], 42), rk, st))
        lines.append(S_DIM + "     " + t["desc"][LANG] + S_R)
    lines.append("")
    lines.append(tr("tw_hint"))
    box(tr(title_key), lines, rgb=ACCENT, width=70)
    try:
        pick = ask("  " + tr("tw_pick"))
    except KeyboardInterrupt:
        p()
        return
    q = pick.strip().lower()
    if q in ("0", "b", ""):
        return
    if q == "r":
        my_active = [t["id"] for t in items if t["id"] in active]
        if not my_active:
            info(tr("tw_no_active"))
            pause()
            return
        if not confirm(tr("tw_revert_q")):
            info(tr("cancelled"))
            return
        for tid in my_active:
            for stp in TWEAK_BY_ID[tid]["revert"]:
                run_step(stp)
            if tid in PROFILE["tweaks"]:
                PROFILE["tweaks"].remove(tid)
        save_profile()
        ok(tr("tw_reverted") % ", ".join(my_active))
        info(tr("tw_explorer_hint"))
        pause()
        return
    if q == "a":
        chosen = items
    else:
        chosen = []
        for tok in re.split(r"[,\s]+", q):
            if tok.isdigit() and 1 <= int(tok) <= len(items):
                chosen.append(items[int(tok) - 1])
    if not chosen:
        err(tr("invalid"))
        pause()
        return
    highs = [t["id"] for t in chosen if t["risk"] == "high"]
    if highs:
        warn_box([tr("tw_high_warn")] + ["  - " + TWEAK_BY_ID[i]["name"][LANG] for i in highs])
    if not confirm(tr("tw_apply_q") % len(chosen),
                   danger=bool(highs) and not DRY_RUN):
        info(tr("cancelled"))
        return
    for t in chosen:
        pw(C_PINK_M, "  " + cute("❀") + " " + t["name"][LANG])
        for stp in t["apply"]:
            run_step(stp)
        if t["id"] not in PROFILE["tweaks"]:
            PROFILE["tweaks"].append(t["id"])
    save_profile()
    ok(tr("tw_applied") % ", ".join(t["id"] for t in chosen))
    info(tr("tw_explorer_hint"))
    info(tr("tw_reboot_note"))
    pause()


def gaming_fso():
    """Tắt Fullscreen Optimization cho 1 exe cụ thể."""
    p()
    info(tr("tw_fso_ask"))
    try:
        path = ask("  " + cute("❯") + " ").strip('" ')
    except KeyboardInterrupt:
        p()
        return
    if not path.lower().endswith(".exe") or not os.path.isfile(path):
        err(tr("tw_fso_bad"))
        pause()
        return
    reg_add(K_LAYERS, path, "~ DISABLEDXMAXIMIZEDWINDOWEDMODE", "REG_SZ")
    ok(tr("tw_fso_done") % path)
    pause()


def gaming_menu():
    while True:
        p()
        lines = ["  1. " + tr("gm_1"),
                 "  2. " + tr("gm_2"),
                 "  3. " + tr("gm_3"),
                 "  0. " + tr("back")]
        box(tr("tw_title_g"), lines, rgb=ACCENT, width=62)
        try:
            c = ask("  " + cute("❯") + " ")
        except KeyboardInterrupt:
            p()
            return
        if c == "1":
            tweak_menu("gaming", "tw_title_g")
        elif c == "2":
            gaming_fso()
        elif c == "3":
            do_ram_free()
            pause()
        else:
            return


def system_menu():
    tweak_menu("system", "tw_title_s")


# ==================================================================== #
# 5. APP OPTIMIZER
# ==================================================================== #
def _startup_entries():
    entries = []
    for hive, key in (("HKCU", K_RUN), ("HKLM", K_RUN_L)):
        rc, out, _e = reg_query(key)
        cur = None
        for ln in out.splitlines():
            ln = ln.rstrip()
            m = re.match(r"^\s{4}(\S+)\s+REG_(SZ|EXPAND_SZ)\s+(.*)$", ln)
            if m:
                entries.append({"hive": hive, "key": key, "name": m.group(1),
                                "value": m.group(3), "kind": "reg"})
    if IS_WIN:
        sf = os.path.join(os.environ.get("APPDATA", ""),
                          "Microsoft", "Windows", "Start Menu", "Programs", "Startup")
        if os.path.isdir(sf):
            for f in os.listdir(sf):
                entries.append({"hive": "FOLDER", "key": sf,
                                "name": f, "value": os.path.join(sf, f), "kind": "file"})
    return entries


def startup_menu():
    p()
    entries = _startup_entries()
    if not entries:
        info(tr("st_none"))
        pause()
        return
    lines = []
    for i, e in enumerate(entries, 1):
        lines.append("%2d. %-22s %s" % (i, pad(e["name"], 22), e["value"]))
    lines.append("")
    lines.append(tr("st_disable_q"))
    box(tr("st_title"), lines, rgb=ACCENT, width=70)
    try:
        pick = ask("  " + cute("❯") + " ")
    except KeyboardInterrupt:
        p()
        return
    q = pick.strip().lower()
    if q in ("", "0", "b"):
        return
    chosen = entries if q == "a" else []
    for tok in re.split(r"[,\s]+", q):
        if tok.isdigit() and 1 <= int(tok) <= len(entries):
            chosen.append(entries[int(tok) - 1])
    if not chosen:
        err(tr("invalid"))
        pause()
        return
    bk = []
    try:
        with open(STARTUP_BK, "r", encoding="utf-8") as f:
            bk = json.load(f)
    except Exception:
        bk = []
    n = 0
    for e in chosen:
        bk.append(e)
        if e["kind"] == "reg":
            reg_del(e["key"], e["name"])
        else:
            if DRY_RUN:
                sim_line("move %s -> %s" % (e["value"], DISABLED_DIR))
            else:
                try:
                    os.makedirs(DISABLED_DIR, exist_ok=True)
                    shutil.move(e["value"], os.path.join(DISABLED_DIR, e["name"]))
                except Exception:
                    pass
        n += 1
    try:
        with open(STARTUP_BK, "w", encoding="utf-8") as f:
            json.dump(bk, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
    ok(tr("st_disabled") % n)
    pause()


def startup_restore():
    try:
        with open(STARTUP_BK, "r", encoding="utf-8") as f:
            bk = json.load(f)
    except Exception:
        bk = []
    if not bk:
        info(tr("none_yet"))
        pause()
        return
    n = 0
    for e in bk:
        if e["kind"] == "reg":
            reg_add(e["key"], e["name"], e["value"], "REG_SZ")
        else:
            if DRY_RUN:
                sim_line("move-back %s" % e["value"])
            else:
                try:
                    os.makedirs(os.path.dirname(e["value"]), exist_ok=True)
                    src = os.path.join(DISABLED_DIR, e["name"])
                    if os.path.isfile(src):
                        shutil.move(src, e["value"])
                except Exception:
                    pass
        n += 1
    try:
        os.remove(STARTUP_BK)
    except Exception:
        pass
    ok(tr("st_restored") % n)
    pause()


APP_CACHES = [
    ("Chrome", ["LOCALAPPDATA:/Google/Chrome/User Data/*/Cache*"]),
    ("Edge", ["LOCALAPPDATA:/Microsoft/Edge/User Data/*/Cache*"]),
    ("Discord", ["APPDATA:/discord/Cache", "APPDATA:/discord/Code Cache"]),
    ("Steam shader", ["LOCALAPPDATA:/Steam/htmlcache"]),
    ("Teams", ["APPDATA:/Microsoft/Teams/Cache"]),
]


def _expand_cache(spec):
    base, rel = spec.split(":/", 1)
    root = os.environ.get(base, "")
    if not root:
        return None
    full = os.path.join(root, *rel.split("/"))
    if "*" in full or "?" in full:
        import glob as _g
        hits = [d for d in _g.glob(full) if os.path.isdir(d)]
        return hits or None
    return [full] if os.path.isdir(full) else None


def cache_menu():
    p()
    info(tr("cache_scan"))
    found = []
    for nm, specs in APP_CACHES:
        for s in specs:
            dirs = _expand_cache(s)
            if dirs:
                for d in dirs:
                    sz, cnt = dir_size(d)
                    if cnt:
                        found.append((nm, d, sz, cnt))
    if not found:
        info(tr("none_yet"))
        pause()
        return
    lines = []
    for i, (nm, d, sz, cnt) in enumerate(found, 1):
        lines.append("%2d. %-14s %10s  %s" % (i, nm, human(sz), d))
    lines.append("")
    lines.append(tr("cache_pick"))
    box(tr("ao_2"), lines, rgb=ACCENT, width=70)
    try:
        pick = ask("  " + cute("❯") + " ")
    except KeyboardInterrupt:
        p()
        return
    q = pick.strip().lower()
    if q in ("", "0"):
        return
    chosen = found if q == "a" else []
    for tok in re.split(r"[,\s]+", q):
        if tok.isdigit() and 1 <= int(tok) <= len(found):
            chosen.append(found[int(tok) - 1])
    if not chosen:
        return
    if not confirm(tr("cl_del_warn")):
        info(tr("cancelled"))
        return
    freed, errs = 0, 0
    for _nm, d, _sz, _cnt in chosen:
        f2, e2 = delete_contents(d)
        freed += f2
        errs += e2
    ok(tr("cl_del_done") % (human(freed), errs))
    pause()


def dns_menu():
    p()
    info(tr("dns_cur"))
    if not confirm(tr("dns_set_q")):
        # offer revert
        if confirm(tr("dns_revert_q")):
            ps("Get-NetAdapter | Where-Object Status -eq 'Up' | ForEach-Object { "
               "Set-DnsClientServerAddress -InterfaceIndex $_.ifIndex -ResetServerAddresses }")
            run(["ipconfig", "/flushdns"])
            ok(tr("dns_done"))
        return
    ps("Get-NetAdapter | Where-Object Status -eq 'Up' | ForEach-Object { "
       "Set-DnsClientServerAddress -InterfaceIndex $_.ifIndex -ServerAddresses 1.1.1.1,8.8.8.8 }")
    run(["ipconfig", "/flushdns"])
    ok(tr("dns_done"))
    pause()


PRIO_MAP = {"1": ("Realtime", "Realtime"), "2": ("High", "High"),
            "3": ("AboveNormal", "AboveNormal"), "4": ("Normal", "Normal"),
            "5": ("BelowNormal", "BelowNormal"), "6": ("Idle", "Idle")}


def prio_menu():
    p()
    info(tr("prio_ask_pid"))
    try:
        pid = ask("  " + cute("❯") + " ")
        info(tr("prio_ask_lvl"))
        lvl = ask("  " + cute("❯") + " ")
    except KeyboardInterrupt:
        p()
        return
    if not pid.isdigit() or lvl not in PRIO_MAP:
        err(tr("pr_bad"))
        pause()
        return
    name, psname = PRIO_MAP[lvl]
    if name == "Realtime":
        warn(tr("prio_rt_warn"))
        if not confirm("", danger=False):
            return
    ps("Get-Process -Id %s -ErrorAction SilentlyContinue | "
       "ForEach-Object { $_.PriorityClass = '%s' }" % (pid, psname))
    ok(tr("prio_done") % (pid, name))
    pause()


def appopt_menu():
    while True:
        p()
        lines = ["  1. " + tr("ao_1"),
                 "  2. " + tr("ao_2"),
                 "  3. " + tr("ao_3"),
                 "  4. " + tr("ao_4"),
                 "  0. " + tr("back")]
        box(tr("ao_title"), lines, rgb=ACCENT, width=62)
        try:
            c = ask("  " + cute("❯") + " ")
        except KeyboardInterrupt:
            p()
            return
        if c == "1":
            startup_menu()
        elif c == "2":
            cache_menu()
        elif c == "3":
            dns_menu()
        elif c == "4":
            prio_menu()
        else:
            return


# ==================================================================== #
# 6. FIXES — sửa lỗi (SCREENSHOT là món chính!)
# ==================================================================== #
def fix_screenshot():
    p()
    info(tr("fx_shot_steps"))
    steps = [
        ("Re-register Snipping Tool / ScreenSketch",
         "Get-AppxPackage Microsoft.ScreenSketch | Foreach { "
         "Add-AppxPackage -DisableDevelopmentMode -Register \"$($_.InstallLocation)\\AppXManifest.xml\" }"),
        ("Bật phím PrtScn mở Snipping Tool",
         "Set-ItemProperty -Path 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer' "
         "-Name PrintScreenKeyForSnippingEnabled -Value 1 -Type DWord"),
        ("Restart Explorer",
         "Stop-Process -Name explorer -Force -ErrorAction SilentlyContinue; "
         "Start-Process explorer"),
        ("Dọn clipboard + restart service",
         "echo $null | clip; Restart-Service Clipsvc -ErrorAction SilentlyContinue"),
    ]
    for i, (desc, script) in enumerate(steps, 1):
        pw(C_PINK_M, "  [%d/%d] %s" % (i, len(steps), desc))
        ps(script)
    ok(tr("done"))
    pause()


def fix_network():
    if not confirm(tr("fx_net_warn")):
        info(tr("cancelled"))
        return
    run(["ipconfig", "/flushdns"])
    run(["netsh", "winsock", "reset"])
    run(["netsh", "int", "tcp", "reset"])
    run(["netsh", "int", "ip", "reset"])
    ok(tr("done") + " (" + tr("tw_reboot_note") + ")")
    pause()


def fix_update():
    if not confirm(tr("fx_wu_warn")):
        info(tr("cancelled"))
        return
    ps("Stop-Service wuauserv,bits -Force -ErrorAction SilentlyContinue")
    run(["cmd", "/c", "ren C:\\Windows\\SoftwareDistribution SoftwareDistribution.old"])
    ps("Start-Service bits -ErrorAction SilentlyContinue; Start-Service wuauserv")
    ok(tr("done"))
    pause()


def fix_store():
    info(tr("fx_store_note"))
    run(["wsreset.exe"])
    pause()


def fix_explorer():
    ps("Stop-Process -Name explorer -Force -ErrorAction SilentlyContinue; Start-Process explorer")
    ok(tr("fx_explorer_ok"))
    pause()


def fix_sfc():
    if not confirm(tr("fx_sfc_warn")):
        info(tr("cancelled"))
        return
    run(["sfc", "/scannow"], timeout=3600)
    ok(tr("done"))
    pause()


def fix_dism():
    if not confirm(tr("fx_dism_warn")):
        info(tr("cancelled"))
        return
    run(["DISM", "/Online", "/Cleanup-Image", "/RestoreHealth"], timeout=7200)
    ok(tr("done"))
    pause()


def fix_audio():
    ps("Restart-Service Audiosrv -Force -ErrorAction SilentlyContinue")
    ok(tr("done"))
    pause()


FIXES = [("fx_1", fix_screenshot), ("fx_2", fix_network), ("fx_3", fix_update),
         ("fx_4", fix_store), ("fx_5", fix_explorer), ("fx_6", fix_sfc),
         ("fx_7", fix_dism), ("fx_8", fix_audio)]


def fixes_menu():
    while True:
        p()
        lines = ["%2d. %s" % (i, tr(k)) for i, (k, _fn) in enumerate(FIXES, 1)]
        lines.append("  0. " + tr("back"))
        box(tr("fx_title"), lines, rgb=ACCENT, width=66)
        try:
            c = ask("  " + tr("fx_pick"))
        except KeyboardInterrupt:
            p()
            return
        if c in ("0", "", "b"):
            return
        if c.isdigit() and 1 <= int(c) <= len(FIXES):
            FIXES[int(c) - 1][1]()
        else:
            err(tr("invalid"))


# ==================================================================== #
#  ★ v5.0.0 "UPDATE BÁ" ★
#    A. AUTO-OPTIMIZE (1 phím dọn tất cả, an toàn)
#    B. BENCHMARK — SAKURA SCORE (CPU / RAM / Disk + lịch sử)
#    N. NETWORK TEST — đo ping, gợi ý DNS
#    M. LIVE MONITOR — dashboard real-time + mascot Sakura
#    P. EXPORT REPORT — báo cáo hệ thống ra .txt
#    + CHANGELOG viewer + UPDATE CHECK (GitHub Releases)
# ==================================================================== #

UPDATE_API = ("https://api.github.com/"
              "repos/victoryvpsvn-star/nexus-optimizer/releases/latest")


class SakuraSpin:
    """Spinner hoa sakura — gọi .tick() giữa các chunk, .end() khi xong."""

    def __init__(self, label=""):
        self.t0 = time.time()
        self.i = 0
        self.label = label
        self.frames = ["❀", "✿", "✾", "❃"] if not ASCII_UI \
            else ["*", "-", "+", "-"]

    def tick(self, extra=""):
        self.i += 1
        f = self.frames[self.i % len(self.frames)]
        el = time.time() - self.t0
        try:
            sys.stdout.write("\r  " + col(C_PINK) + f + S_R + " " +
                             self.label + S_DIM + "  %5.1fs  %s" %
                             (el, extra) + S_R + "   ")
            sys.stdout.flush()
        except Exception:
            pass

    def end(self):
        try:
            sys.stdout.write("\r" + " " * min(78, vis_len(self.label) + 30)
                             + "\r")
            sys.stdout.flush()
        except Exception:
            pass


# ------------------------------------------------------------------ #
# MASCOT SAKURA — mood đổi theo CPU / RAM
# ------------------------------------------------------------------ #
def pet_face(cpu=0.0, ram=0.0):
    """Trả về (mặt, key câu nói) theo mức tải máy."""
    if ASCII_UI:
        faces = {"hot": "(>_<)", "work": "('o')", "full": "(o_o)",
                 "happy": "(^_^)"}
    else:
        faces = {"hot": "(>_<)", "work": "(•̀ᴗ•́)و", "full": "(￣▽￣)",
                 "happy": "(◕‿◕)❀"}
    if ram >= 90 or cpu >= 90:
        return faces["hot"], "pet_hot"
    if cpu >= 60:
        return faces["work"], "pet_work"
    if ram >= 75:
        return faces["full"], "pet_full"
    return faces["happy"], "pet_happy"


def pet_line(prefix="  "):
    cp = cpu_pct()
    m = mem_info()
    face, key = pet_face(cp, m.pct)
    pw(C_PINK_M, "%s%s  %s" % (prefix, face, tr(key)))
    return cp, m


# ------------------------------------------------------------------ #
# M. LIVE MONITOR — dashboard tự refresh + mascot
# ------------------------------------------------------------------ #
def live_monitor():
    p()
    info(tr("lm_hint"))
    time.sleep(0.8)
    try:
        while True:
            clear()
            banner()
            header_line()
            rule()
            render_dashboard()
            pet_line()
            pw(C_GRY, S_DIM + "  Ctrl+C / Q = " + tr("ctrlc_back") +
               S_R)
            time.sleep(1.5)
    except KeyboardInterrupt:
        p()


# ------------------------------------------------------------------ #
# B. BENCHMARK — SAKURA SCORE (pure Python, không cần part ngoài)
# ------------------------------------------------------------------ #
def _bench_cpu_block(lo, hi):
    """Đếm số nguyên tố trong [lo, hi) — khối lượng cố định."""
    cnt = 0
    for n in range(lo if lo % 2 else lo + 1, hi, 2):
        if n < 9:
            if n in (3, 5, 7):
                cnt += 1
            continue
        is_p = True
        for d in range(3, int(n ** 0.5) + 1, 2):
            if n % d == 0:
                is_p = False
                break
        if is_p:
            cnt += 1
    return cnt


def _bench_cpu(spin, budget=1.2):
    """Time-boxed: chạy đúng ~budget giây, điểm theo tốc độ primes/s
    -> máy nào cũng đo trong cùng thời gian, công bằng hơn."""
    lo, blk, total = 10000, 10000, 0
    t0 = time.time()
    while time.time() - t0 < budget:
        total += _bench_cpu_block(lo, lo + blk)
        lo += blk
        if spin:
            spin.tick("primes=%d" % total)
    el = max(1e-6, time.time() - t0)
    return (total / el), total   # primes per second


def _bench_ram(spin):
    size = 48 * 1024 * 1024
    a = bytearray(size)
    pat = b"\xA5" * size
    t0 = time.time()
    flows = 0
    for _ in range(3):
        a[:] = pat            # 1 write flow
        flows += 1
        if spin:
            spin.tick("fill")
        _ = bytes(a)          # read + write = 2 flows
        flows += 2
        if spin:
            spin.tick("copy")
    el = max(1e-6, time.time() - t0)
    mbps = (flows * size / 1e6) / el
    return mbps


def _bench_disk(spin):
    if DRY_RUN:
        if spin:
            spin.tick("[SIM]")
        return 350.0, 500.0, True
    fd, path = tempfile.mkstemp(prefix="sakura_bench_", suffix=".bin")
    sim = False
    try:
        chunk = b"\x53\x41\x4B\x55\x52\x41" * (1024 * 1024 // 6)  # ~1MB
        nchunk = 24
        with os.fdopen(fd, "wb") as f:
            t0 = time.time()
            for _ in range(nchunk):
                f.write(chunk)
                if spin:
                    spin.tick("write")
            f.flush()
            os.fsync(f.fileno())
            wt = max(1e-6, time.time() - t0)
        with open(path, "rb") as f:
            t0 = time.time()
            while f.read(1024 * 1024):
                if spin:
                    spin.tick("read ")
            rt = max(1e-6, time.time() - t0)
        return (nchunk / wt), (nchunk / rt), sim
    finally:
        try:
            os.remove(path)
        except Exception:
            pass


def _rank_of(score):
    if score < 300:
        return tr("bm_rank_bronze"), C_GRY
    if score < 500:
        return tr("bm_rank_silver"), C_CYA
    if score < 700:
        return tr("bm_rank_gold"), C_YEL
    if score < 850:
        return tr("bm_rank_platinum"), C_WHT
    if score < 950:
        return tr("bm_rank_diamond"), C_PUR
    return tr("bm_rank_legend"), C_PINK_D


def benchmark():
    p()
    box(tr("bm_title"), trl("bm_intro"), rgb=ACCENT, width=62)
    if not confirm(tr("bm_q")):
        info(tr("cancelled"))
        return
    p()
    rule()
    # --- CPU ---
    pw(C_PINK_M, "  ❀ " + tr("bm_cpu_test"))
    sp = SakuraSpin("  CPU")
    rate, primes = _bench_cpu(sp)
    sp.end()
    cpu_n = max(10, min(1000, int(rate / 200.0)))
    ok(tr("bm_cpu_done") % (primes, int(rate)))
    # --- RAM ---
    pw(C_PINK_M, "  ❀ " + tr("bm_ram_test"))
    sp = SakuraSpin("  RAM")
    ram_mbps = _bench_ram(sp)
    sp.end()
    ram_n = max(10, min(1000, int(ram_mbps / 3.5)))
    ok(tr("bm_ram_done") % int(ram_mbps))
    # --- Disk ---
    pw(C_PINK_M, "  ❀ " + tr("bm_disk_test"))
    sp = SakuraSpin("  Disk")
    w_mbps, r_mbps, sim = _bench_disk(sp)
    sp.end()
    disk_n = max(10, min(1000, int(((w_mbps + r_mbps) / 2.0) * 0.8)))
    if sim:
        warn(tr("bm_disk_sim") % (int(w_mbps), int(r_mbps)))
    else:
        ok(tr("bm_disk_done") % (int(w_mbps), int(r_mbps)))
    # --- Score ---
    score = int(0.4 * cpu_n + 0.3 * ram_n + 0.3 * disk_n)
    rank, rgb = _rank_of(score)
    p()
    box(tr("bm_result_title"),
        ["  %s  %s%d / 1000%s" % (tr("bm_total"), S_BOLD, score, S_R),
         "  %s  %s" % (tr("bm_rank"), col(rgb) + S_BOLD + rank + S_R),
         "",
         "  CPU  : %s   (%d/1000)" % (gauge(cpu_n / 10.0), cpu_n),
         "  RAM  : %s   (%d/1000)" % (gauge(ram_n / 10.0), ram_n),
         "  Disk : %s   (%d/1000)" % (gauge(disk_n / 10.0), disk_n)],
        rgb=rgb if rgb != C_WHT else ACCENT, width=62)
    # --- Lưu lịch sử ---
    hist = PROFILE.setdefault("bench_history", [])
    hist.append({"score": score, "cpu": cpu_n, "ram": ram_n,
                 "disk": disk_n, "at": now_iso()})
    del hist[:-10]
    save_profile()
    ok(tr("bm_saved"))
    if len(hist) >= 2:
        p()
        lines = [tr("bm_hist_line") %
                 (h.get("score", 0), h.get("cpu", 0), h.get("ram", 0),
                  h.get("disk", 0), str(h.get("at", "?"))[:16])
                 for h in hist[-6:]]
        box(tr("bm_hist_title"), lines, rgb=ACCENT, width=62)
    info(tr("bm_tip"))
    pause()


# ------------------------------------------------------------------ #
# N. NETWORK TEST — đo ping, gợi ý DNS nhanh nhất
# ------------------------------------------------------------------ #
NET_HOSTS = [
    ("1.1.1.1",    "Cloudflare DNS"),
    ("1.0.0.1",    "Cloudflare 2"),
    ("8.8.8.8",    "Google DNS"),
    ("9.9.9.9",    "Quad9 DNS"),
    ("google.com", "Google"),
    ("github.com", "GitHub"),
]

_PING_SAMPLE = ("\r\nReply from 1.1.1.1: bytes=32 time=11ms TTL=57\r\n"
                "Reply from 1.1.1.1: bytes=32 time=14ms TTL=57\r\n"
                "Reply from 1.1.1.1: bytes=32 time=9ms TTL=57\r\n"
                "Reply from 1.1.1.1: bytes=32 time=12ms TTL=57\r\n")


def _parse_ping(out):
    """Bắt được cả Windows EN (time=) lẫn Windows VI (Thời gian=) + Linux."""
    ts = re.findall(r"(?:time|gian)\s*[=<]\s*([\d.]+)\s*ms", out, re.I)
    return [float(t) for t in ts]


def _ping_host(host, n=4):
    sim = False
    times, got = [], 0
    if IS_WIN and not DRY_RUN:
        rc, out, _e = run_read(["ping", "-n", str(n), host], timeout=20)
        times = _parse_ping(out)
        got = out.count("TTL=")
        got = max(got, len(times))
    elif DRY_RUN and IS_WIN:
        # Windows dry-run: vẫn ping thật (chỉ đọc, an toàn) nếu kịp; kẹt thì mô phỏng
        rc, out, _e = run_read(["ping", "-n", str(n), host], timeout=8)
        times = _parse_ping(out)
        got = max(out.count("TTL="), len(times))
        sim = not times
    else:
        sim = True
    if not times:
        rng = random.Random(hash(host) & 0xFFFF)
        times = [rng.uniform(8, 45) for _ in range(n)]
        got = n
        sim = True
    loss = max(0, n - got)
    return times, loss, sim


def network_test():
    p()
    box(tr("nt_title"), trl("nt_intro"), rgb=ACCENT, width=62)
    p()
    rows = []
    sim_any = False
    for host, label in NET_HOSTS:
        pw(C_GRY, "  " + cute("❯") + " %s (%s)..." % (host, label))
        times, loss, sim = _ping_host(host)
        sim_any = sim_any or sim
        if times:
            rows.append((host, min(times), sum(times) / len(times),
                         max(times), 100.0 * loss / 4.0))
        else:
            rows.append((host, None, None, None, 100.0))
    p()
    rule()
    pw(C_PINK_L, "  %-16s %8s %8s %8s %8s" %
       (tr("nt_col_host"), tr("nt_col_avg"), tr("nt_col_min"),
        tr("nt_col_max"), tr("nt_col_loss")))
    dns_rows = []
    for host, mn, avg, mx, loss in rows:
        if avg is None:
            pw(C_RED, "  %-16s %8s %8s %8s %7.0f%%" %
               (host, "-", "-", "-", loss))
            continue
        c = C_GRN if avg < 30 else (C_YEL if avg < 80 else C_RED)
        pw(c, "  %-16s %7.1fms %7.1fms %7.1fms %7.0f%%" %
           (host, avg, mn, mx, loss))
        if host.endswith(".1") or host in ("8.8.8.8", "9.9.9.9"):
            dns_rows.append((avg, host))
    rule()
    if dns_rows:
        dns_rows.sort()
        best = dns_rows[0][1]
        ok(tr("nt_best") % best)
        avg = dns_rows[0][0]
        key = "nt_good" if avg < 25 else ("nt_ok" if avg < 80 else "nt_bad")
        pw(C_PINK_M, "  " + tr(key))
        info(tr("nt_dns_hint"))
    if sim_any:
        warn(tr("nt_sim_note"))
    pause()


# ------------------------------------------------------------------ #
# P. EXPORT REPORT — báo cáo hệ thống ra .txt
# ------------------------------------------------------------------ #
def build_report():
    L = []
    L.append("=" * 62)
    L.append("  SAKURA TOOL — NEXUS OPTIMIZER  v%s  — SYSTEM REPORT" % VERSION)
    L.append("  %s" % now_iso())
    L.append("=" * 62)
    m = mem_info()
    L.append("")
    L.append("[ SYSTEM ]")
    L.append("  Hostname : %s" % (platform.node() or "?"))
    L.append("  OS       : %s %s" % (platform.system(), platform.release()))
    L.append("  Version  : %s" % platform.version())
    L.append("  Machine  : %s" % platform.machine())
    L.append("  CPU      : %s" % (platform.processor() or platform.machine()))
    L.append("  Python   : %s" % platform.python_version())
    L.append("  Mode     : %s" % ("SIM dry-run" if DRY_RUN else
                                 ("ADMIN" if is_admin() else "USER")))
    L.append("  UUID     : %s" % PROFILE.get("uuid", "?"))
    L.append("  Visits   : %s   Lang: %s" %
             (PROFILE.get("visits", 0), LANG))
    up = int(time.time() - boot_time()) if boot_time() else 0
    L.append("  Uptime   : %dh%02dm" % (up // 3600, (up % 3600) // 60))
    L.append("")
    L.append("[ MEMORY / DISK ]")
    L.append("  RAM: %s / %s (%.0f%%)" %
             (human(m.used), human(m.total), m.pct))
    for dev, total, used, free in disk_list()[:6]:
        pct = 100.0 * used / max(1, total) if total else 0
        L.append("  Disk %s: %s / %s (%.0f%%) — free %s" %
                 (dev, human(used), human(total), pct, human(free)))
    L.append("")
    L.append("[ TOP PROCESSES ]")
    for pid, nm, sz in top_procs(5):
        L.append("  %-24s %8s  (pid %d)" % (nm, human(sz), pid))
    L.append("")
    L.append("[ TWEAKS ACTIVE ]  (%d)" % len(PROFILE.get("tweaks", [])))
    for tid in PROFILE.get("tweaks", []):
        t = TWEAK_BY_ID.get(tid)
        if t:
            L.append("  - %s (%s) [%s]" % (tid, t["name"][LANG], t["risk"]))
    hist = PROFILE.get("bench_history", [])
    L.append("")
    L.append("[ BENCHMARK HISTORY ]")
    if not hist:
        L.append("  (no benchmark yet — run [B] BENCHMARK)")
    for h in hist:
        L.append("  score=%4d  cpu=%4d ram=%4d disk=%4d  %s" %
                 (h.get("score", 0), h.get("cpu", 0), h.get("ram", 0),
                  h.get("disk", 0), str(h.get("at", "?"))[:16]))
    L.append("")
    L.append("[ CMD LOG — last 20 ]")
    for ln in CMD_LOG[-20:]:
        L.append("  " + ln)
    L.append("")
    L.append("  " + petal() * 3 + " generated by Sakura Tool CMD " +
             petal() * 3)
    return L


def export_report():
    p()
    info(tr("rp_intro"))
    content = "\n".join(build_report()) + "\n"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    fname = "sakura_report_%s.txt" % stamp
    path = None
    for cand in (os.path.join(os.getcwd(), fname),
                 os.path.join(APP_DIR, fname)):
        try:
            with open(cand, "w", encoding="utf-8") as f:
                f.write(content)
            path = cand
            break
        except Exception:
            continue
    if path:
        ok(tr("rp_ok") % path)
    else:
        err(tr("rp_fail"))
    pause()


# ------------------------------------------------------------------ #
# A. AUTO-OPTIMIZE — MODE BÁ (1 phím, chỉ dùng việc AN TOÀN)
# ------------------------------------------------------------------ #
def _auto_plan():
    """Chuẩn bị kế hoạch auto: dọn an toàn + tweak mức THẤP chưa bật."""
    rows, _total = scan_cleanup(show=False)
    safe_names = {"Temp user", "Temp Windows", "Update cache", "Thumbnails"}
    disk_pick = [r for r in rows if r[0] in safe_names]
    active = set(PROFILE.get("tweaks", []))
    todo = [t for t in TWEAKS
            if t["risk"] == "low" and t["id"] != "g9"
            and t["id"] not in active]
    return disk_pick, todo


def auto_optimize():
    p()
    warn_box(trl("ao_warn"), width=66)
    disk_pick, todo = _auto_plan()
    p()
    box(tr("ao_plan_title"),
        [tr("ao_plan_disk") % (len(disk_pick),
                               human(sum(r[2] for r in disk_pick))),
         tr("ao_plan_tw") % len(todo)] +
        ["   - " + t["name"][LANG] for t in todo[:8]] +
        ([S_DIM + "   ... +%d" % (len(todo) - 8) + S_R]
         if len(todo) > 8 else []),
        rgb=ACCENT, width=66)
    if IS_WIN and not is_admin():
        warn(tr("ao_admin_note"))
    if not confirm(tr("ao_q")):
        info(tr("cancelled"))
        return
    if not disk_pick and not todo:
        info(tr("ao_none"))
        pause()
        return
    # --- Step 1: RAM ---
    p()
    pw(C_PINK_M, S_BOLD + "  [1/3] " + tr("ao_step1") + S_R)
    sp = SakuraSpin("  RAM")
    b_free, a_free, cnt = do_ram_free()
    sp.end()
    ok(tr("cl_ram_freed") % human(max(0, a_free - b_free)))
    # --- Step 2: Disk an toàn ---
    pw(C_PINK_M, S_BOLD + "  [2/3] " + tr("ao_step2") + S_R)
    freed_disk, errs = do_cleanup_disk(disk_pick)
    ok(tr("ao_freed_disk") % (human(freed_disk), errs))
    # --- Step 3: tweak mức thấp ---
    pw(C_PINK_M, S_BOLD + "  [3/3] " + tr("ao_step3") + S_R)
    applied = 0
    for t in todo:
        pw(C_GRY, "    " + cute("❀") + " " + t["name"][LANG])
        for stp in t["apply"]:
            run_step(stp)
        if t["id"] not in PROFILE["tweaks"]:
            PROFILE["tweaks"].append(t["id"])
        applied += 1
    save_profile()
    # --- Summary ---
    p()
    box(tr("ao_done_title"),
        [tr("ao_freed_disk") % (human(freed_disk), errs),
         tr("ao_ram_line") % human(max(0, a_free - b_free)),
         tr("ao_tweaks_n") % applied,
         "",
         S_DIM + tr("tw_explorer_hint") + S_R,
         S_DIM + tr("tw_reboot_note") + S_R],
        rgb=C_GRN, width=66)
    cp, _m = pet_line()
    ok(tr("ao_bye") % pet_face(cp, _m.pct)[0])
    pause()


def quick_clean():
    """Dọn nhanh cho CLI --action clean (chỉ RAM + temp an toàn)."""
    rows, total = scan_cleanup(show=True)
    disk_pick = [r for r in rows
                 if r[0] in {"Temp user", "Temp Windows",
                             "Update cache", "Thumbnails"}]
    if not confirm(tr("qc_q") % human(sum(r[2] for r in disk_pick))):
        info(tr("cancelled"))
        return
    b_free, a_free, _cnt = do_ram_free()
    freed, errs = do_cleanup_disk(disk_pick)
    box(tr("qc_done_title"),
        [tr("ao_freed_disk") % (human(freed), errs),
         tr("ao_ram_line") % human(max(0, a_free - b_free))],
        rgb=C_GRN, width=62)


# ------------------------------------------------------------------ #
# CHANGELOG + UPDATE CHECK
# ------------------------------------------------------------------ #
CHANGELOG = [
    ("5.0.0", "UPDATE BÁ ★",
     ["AUTO-OPTIMIZE 1 phím: RAM + dọn dẹp an toàn + toàn bộ tweak mức thấp",
      "BENCHMARK SAKURA SCORE: đo CPU / RAM / Disk, xếp hạng + lưu lịch sử",
      "NETWORK TEST: đo ping Cloudflare / Google / GitHub, gợi ý DNS tốt nhất",
      "LIVE MONITOR: dashboard tự refresh + mascot Sakura phản ứng theo tải",
      "EXPORT REPORT: xuất báo cáo hệ thống đầy đủ ra file .txt",
      "+5 tweak mới: chuột/bàn phím, tắt app nền, tắt Bing Search, privacy++, Game Mode ON",
      "CLI direct: --action auto|bench|ping|report|monitor|clean|info (+ --yes)",
      "Settings: xem CHANGELOG + kiểm tra update GitHub"],
     ["AUTO-OPTIMIZE one-key: RAM + safe cleanup + all low-risk tweaks",
      "BENCHMARK SAKURA SCORE: CPU / RAM / Disk test, rank + history",
      "NETWORK TEST: ping Cloudflare / Google / GitHub, best-DNS hint",
      "LIVE MONITOR: auto-refresh dashboard + Sakura mascot reacting to load",
      "EXPORT REPORT: full system report to a .txt file",
      "+5 new tweaks: mouse/keys, background apps, Bing Search, privacy++, Game Mode ON",
      "CLI direct: --action auto|bench|ping|report|monitor|clean|info (+ --yes)",
      "Settings: CHANGELOG viewer + GitHub update check"]),
    ("4.6.0", "CMD Edition",
     ["Bản CMD đầu tiên: menu 1-9, mục 9 là Backup && Restore",
      "Dashboard CPU/RAM/Disk, dọn Disk+RAM cùng lúc, Gaming Mode",
      "Tinh chỉnh, App Optimizer, Fixes (sửa SCREENSHOT...), Services, Processes",
      "Người mới: hỏi ngôn ngữ Anh/Việt + intro; người cũ: vào thẳng menu"],
     ["First CMD edition: menu 1-9, item 9 is Backup && Restore",
      "CPU/RAM/Disk dashboard, Disk+RAM cleanup together, Gaming Mode",
      "Tweaks, App Optimizer, Fixes (SCREENSHOT repair...), Services, Processes",
      "New users: language ask + intro; returning users: straight to menu"]),
    ("1.2.0", "GUI Portable x64",
     ["Bản GUI (Electron) chủ đề Sakura pink, dashboard trực quan"],
     ["GUI edition (Electron) with Sakura pink theme + visual dashboard"]),
]


def changelog_view():
    p()
    for ver, tag, vi, en in CHANGELOG:
        lines = vi if LANG == "vi" else en
        rgb = C_PINK_M if ver == "5.0.0" else ACCENT
        box("v%s — %s" % (ver, tag),
            ["✦ " + ln for ln in lines], rgb=rgb, width=66)
    info(tr("ch_hint"))
    pause()


def _ver_cmp(a, b):
    def ints(s):
        return [int(x) for x in re.findall(r"\d+", str(s))[:4]] or [0]
    ia, ib = ints(a), ints(b)
    while len(ia) < len(ib):
        ia.append(0)
    while len(ib) < len(ia):
        ib.append(0)
    return (ia > ib) - (ia < ib)


def check_update():
    p()
    info(tr("up_check"))
    try:
        import urllib.request as _ur
        req = _ur.Request(UPDATE_API, headers={
            "User-Agent": "SakuraTool-CMD/%s" % VERSION,
            "Accept": "application/vnd.github+json"})
        with _ur.urlopen(req, timeout=8) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        latest = str(data.get("tag_name") or data.get("name") or "")
        ver = latest.lstrip("vV")
        body = (data.get("body") or "").strip()
        if _ver_cmp(ver, VERSION) > 0:
            box(tr("up_new_title") % ver,
                (body.splitlines()[:10] or [tr("up_see")]),
                rgb=C_GRN, width=66)
        elif _ver_cmp(ver, VERSION) == 0:
            ok(tr("up_uptodate") % VERSION)
        else:
            info(tr("up_dev") % (VERSION, ver))
    except Exception:
        warn(tr("up_offline"))
    pause()


# ==================================================================== #
# 7. DỊCH VỤ — Windows Services
# ==================================================================== #
SVC_LIST = [
    ("SysMain",            "Superfetch/Prefetch — SSD hay giật thì tắt"),
    ("WSearch",            "Windows Search indexing — tốn CPU/disk"),
    ("DiagTrack",          "Telemetry (Connected User Experiences)"),
    ("dmwappushservice",   "WAP Push (telemetry liên quan)"),
    ("MapsBroker",         "Downloaded Maps Manager"),
    ("XblAuthManager",     "Xbox Live Auth"),
    ("XblGameSave",        "Xbox Live Game Save"),
    ("XboxNetApiSvc",      "Xbox Live Networking"),
    ("XboxGipSvc",         "Xbox Accessory Management"),
    ("Fax",                "Fax"),
    ("RemoteRegistry",     "Remote Registry — nên tắt vì bảo mật"),
    ("WalletService",      "Wallet"),
]


def svc_status(name):
    """Trả (state_str, starttype_str)."""
    if not IS_WIN or DRY_RUN:
        return ("?", "?")
    rc, out, _e = run_read(["sc", "query", name])
    m = re.search(r"STATE\s+:\s+\d+\s+([A-Z_]+)", out)
    state = m.group(1) if m else "?"
    rc, out2, _e = run_read(["sc", "qc", name])
    m2 = re.search(r"START_TYPE\s+:\s+(\d+)\s+([A-Z_]+)", out2)
    st = m2.group(1) if m2 else "?"
    return (state, st)


def _st_human(st):
    if st == "4" or st == "DISABLED":
        return col(C_RED) + tr("sv_st_dis") + S_R
    if st == "2" or st == "AUTO_START":
        return tr("sv_auto")
    if st == "3" or st == "DEMAND_START":
        return tr("sv_demand")
    return "?"


def services_menu():
    while True:
        p()
        lines = []
        for i, (nm, desc) in enumerate(SVC_LIST, 1):
            state, st = svc_status(nm)
            lines.append("%2d. %-20s %-9s %-9s %s" % (i, nm, state, _st_human(st), desc))
        lines.append("")
        lines.append(tr("sv_actions"))
        box(tr("sv_title"), lines, rgb=ACCENT, width=72)
        try:
            q = ask("  " + cute("❯") + " ").strip().lower()
        except KeyboardInterrupt:
            p()
            return
        if q in ("0", "b", ""):
            return
        if q == "p":
            if not confirm(tr("sv_preset_q")):
                info(tr("cancelled"))
                continue
            for nm, start in (("DiagTrack", "disabled"), ("Fax", "disabled"),
                              ("RemoteRegistry", "disabled"),
                              ("XblAuthManager", "demand"), ("XblGameSave", "demand"),
                              ("XboxNetApiSvc", "demand"), ("MapsBroker", "demand"),
                              ("dmwappushservice", "disabled")):
                svc_cmd("config", nm, ["start=", start])
            ok(tr("sv_done_act") % "gaming preset")
            pause()
            continue
        did = []
        for tok in re.split(r"[,\s]+", q):
            m2 = re.match(r"^(\d+)([sxadi])$", tok)
            if not m2:
                if tok:
                    err(tr("sv_bad") % tok)
                continue
            idx, act = int(m2.group(1)), m2.group(2)
            if not (1 <= idx <= len(SVC_LIST)):
                err(tr("sv_bad") % str(idx))
                continue
            nm = SVC_LIST[idx - 1][0]
            if act == "i":
                if not confirm(tr("sv_disable_warn") + " (" + nm + ")"):
                    continue
                svc_cmd("config", nm, ["start=", "disabled"])
            elif act == "a":
                svc_cmd("config", nm, ["start=", "auto"])
            elif act == "d":
                svc_cmd("config", nm, ["start=", "demand"])
            elif act == "s":
                svc_cmd("start", nm)
            elif act == "x":
                svc_cmd("stop", nm)
            did.append(nm + ":" + act)
        if did:
            ok(tr("sv_done_act") % ", ".join(did))
            pause()


# ==================================================================== #
# 8. TIẾN TRÌNH — Processes
# ==================================================================== #
def processes_menu():
    while True:
        p()
        rows = []
        if psutil:
            for pr in psutil.process_iter(["pid", "name", "memory_info"]):
                try:
                    rows.append((pr.info["pid"], str(pr.info["name"])[:26],
                                 pr.info["memory_info"].rss if pr.info["memory_info"] else 0))
                except Exception:
                    pass
            rows.sort(key=lambda r: -r[2])
            rows = rows[:15]
        else:
            rows = top_procs(15)
        lines = ["%6s  %-26s %9s %7s" % (tr("pr_pid"), tr("pr_name"), tr("pr_mem"), tr("pr_cpu"))]
        for pid, nm, sz in rows:
            lines.append("%6d  %-26s %9s %7s" % (pid, nm, human(sz), "-"))
        lines.append("")
        lines.append(tr("pr_hint"))
        box(tr("pr_title"), lines, rgb=ACCENT, width=64)
        try:
            q = ask("  " + cute("❯") + " ").strip().lower()
        except KeyboardInterrupt:
            p()
            return
        if q in ("0", "b", ""):
            return
        if q.startswith("k") and any(ch.isdigit() for ch in q):
            pid = "".join(ch for ch in q if ch.isdigit())
            pid = int(pid)
            nm = "?"
            if psutil:
                try:
                    nm = psutil.Process(pid).name()
                except Exception:
                    err(tr("pr_bad"))
                    continue
            if not confirm(tr("pr_kill_q") + " [%d %s]" % (pid, nm),
                           danger=not DRY_RUN):
                info(tr("cancelled"))
                continue
            if DRY_RUN or not IS_WIN:
                if DRY_RUN:
                    sim_line("taskkill /PID %d /F" % pid)
            else:
                if psutil:
                    try:
                        psutil.Process(pid).kill()
                    except Exception:
                        run(["taskkill", "/PID", str(pid), "/F"])
                else:
                    run(["taskkill", "/PID", str(pid), "/F"])
            ok(tr("pr_kill_done") % str(pid))
            pause()
        elif q.startswith("x "):
            nm = q[2:].strip()
            procs = []
            if psutil:
                for pr in psutil.process_iter(["pid", "name"]):
                    try:
                        if pr.info["name"] and nm.lower() in str(pr.info["name"]).lower():
                            procs.append((pr.info["pid"], pr.info["name"]))
                    except Exception:
                        pass
            if not procs:
                info(tr("pr_none"))
                continue
            if not confirm(tr("pr_byname_cnt") % (len(procs), nm), danger=not DRY_RUN):
                info(tr("cancelled"))
                continue
            for pid, _n in procs:
                if DRY_RUN:
                    sim_line("taskkill /PID %d /F" % pid)
                elif psutil:
                    try:
                        psutil.Process(pid).kill()
                    except Exception:
                        pass
                else:
                    run(["taskkill", "/PID", str(pid), "/F"])
            ok(tr("pr_kill_done") % nm)
            pause()
        elif q.startswith("p "):
            pid = q[2:].strip()
            if not pid.isdigit():
                err(tr("pr_bad"))
                continue
            info(tr("prio_ask_lvl"))
            try:
                lvl = ask("  " + cute("❯") + " ")
            except KeyboardInterrupt:
                p()
                continue
            if lvl not in PRIO_MAP:
                err(tr("pr_bad"))
                continue
            name, psname = PRIO_MAP[lvl]
            if name == "Realtime":
                warn(tr("prio_rt_warn"))
                if not confirm(tr("prio_rt_warn")):
                    continue
            ps("Get-Process -Id %s -ErrorAction SilentlyContinue | "
               "ForEach-Object { $_.PriorityClass = '%s' }" % (pid, psname))
            ok(tr("prio_done") % (pid, name))
            pause()
        else:
            err(tr("invalid"))


# ==================================================================== #
# 9. BACKUP && RESTORE
# ==================================================================== #
def _backup_zip_paths():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    return sorted([os.path.join(BACKUP_DIR, f) for f in os.listdir(BACKUP_DIR)
                   if f.startswith("sakura_backup_") and f.endswith(".zip")],
                  reverse=True)


def create_backup():
    p()
    os.makedirs(BACKUP_DIR, exist_ok=True)
    pw(C_PINK_M, "  " + tr("bk_creating"))
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    zpath = os.path.join(BACKUP_DIR, "sakura_backup_%s.zip" % stamp)
    reg_files = []
    manifest = {
        "sakura_backup": True,
        "version": VERSION,
        "created": now_iso(),
        "uuid": PROFILE.get("uuid"),
        "host": platform.node(),
        "os": "%s %s" % (platform.system(), platform.release()),
        "tweaks": list(PROFILE.get("tweaks", [])),
        "lang": PROFILE.get("lang"),
        "theme": PROFILE.get("theme"),
        "reg_keys": [],
        "reg_files": [],
        "services": [],
    }
    reg_keys = [K_RUN, K_RUN_L]
    for tid in manifest["tweaks"]:
        reg_keys += TWEAK_BY_ID[tid]["keys"] if tid in TWEAK_BY_ID else []
    reg_keys = sorted(set(reg_keys))
    tmp = tempfile.mkdtemp(prefix="sakura_bk_")
    try:
        if IS_WIN and not DRY_RUN:
            for k in reg_keys:
                fn = "reg_%s.reg" % re.sub(r"[^A-Za-z0-9]+", "_", k)[-60:]
                fpath = os.path.join(tmp, fn)
                rc, _o, _e = reg_export(k, fpath)
                if rc == 0 and os.path.isfile(fpath):
                    reg_files.append((fpath, fn))
                    manifest["reg_keys"].append(k)
                    manifest["reg_files"].append(fn)
            rc, out, _e = run_read(["sc", "query", "state=", "all"])
            if rc == 0:
                with open(os.path.join(tmp, "services_all.txt"), "w",
                          encoding="utf-8", errors="replace") as f:
                    f.write(out)
            for nm, _d in SVC_LIST:
                _st, stt = svc_status(nm)
                if stt and stt != "?":
                    startmap = {"2": "auto", "3": "demand", "4": "disabled"}
                    start = startmap.get(stt)
                    if start:
                        manifest["services"].append({"name": nm, "start": start})
        else:
            info(tr("bk_no_reg"))
        # config + manifest
        cfg = dict(PROFILE)
        cfg.pop("_new", None)
        with open(os.path.join(tmp, "config.json"), "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        manifest["files"] = sorted(os.listdir(tmp))
        with open(os.path.join(tmp, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for fn in sorted(os.listdir(tmp)):
                z.write(os.path.join(tmp, fn), fn)
            for fpath, fn in reg_files:
                z.write(fpath, fn)
        ok(tr("bk_created") % (zpath, human(os.path.getsize(zpath))))
        lines = ["- " + tr("bk_manifest"), "- " + tr("bk_reg_files") % len(reg_files)]
        if manifest["services"]:
            lines.append("- " + tr("bk_sv_snap") + " (%d)" % len(manifest["services"]))
        box(tr("bk_title"), lines, rgb=C_GRN, width=62)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    pause()


def restore_backup():
    zips = _backup_zip_paths()
    if not zips:
        info(tr("bk_none"))
        pause()
        return
    lines = ["%2d. %s  (%s)" % (i, os.path.basename(z), human(os.path.getsize(z)))
             for i, z in enumerate(zips, 1)]
    lines.append("")
    lines.append(tr("bk_pick"))
    box(tr("bk_title"), lines, rgb=ACCENT, width=66)
    try:
        pick = ask("  " + cute("❯") + " ")
    except KeyboardInterrupt:
        p()
        return
    if not pick.isdigit() or not (1 <= int(pick) <= len(zips)):
        info(tr("cancelled"))
        return
    zpath = zips[int(pick) - 1]
    warn_box([os.path.basename(zpath)])
    if not confirm(tr("bk_rest_warn"), danger=True):
        info(tr("cancelled"))
        return
    tmp = tempfile.mkdtemp(prefix="sakura_rs_")
    try:
        with zipfile.ZipFile(zpath) as z:
            z.extractall(tmp)
        man = {}
        try:
            with open(os.path.join(tmp, "manifest.json"), "r", encoding="utf-8") as f:
                man = json.load(f)
        except Exception:
            pass
        n_reg = 0
        for fn in man.get("reg_files", []):
            reg_import(os.path.join(tmp, fn))
            n_reg += 1
        if n_reg:
            ok(tr("bk_import_done") % n_reg)
        n_svc = 0
        for s in man.get("services", []):
            svc_cmd("config", s["name"], ["start=", s["start"]])
            n_svc += 1
        if n_svc:
            ok(tr("bk_svc_done") % n_svc)
        cfgp = os.path.join(tmp, "config.json")
        if os.path.isfile(cfgp):
            try:
                with open(cfgp, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                for k in ("lang", "theme"):
                    if k in cfg:
                        PROFILE[k] = cfg[k]
                if cfg.get("lang"):
                    set_lang(cfg["lang"])
                if cfg.get("theme"):
                    set_theme(cfg["theme"])
                save_profile()
            except Exception:
                pass
        ok(tr("bk_rest_done") % os.path.basename(zpath))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    pause()


def list_backups():
    zips = _backup_zip_paths()
    if not zips:
        info(tr("bk_none"))
    else:
        lines = ["%2d. %s  %s" % (i, os.path.basename(z),
                                  datetime.fromtimestamp(os.path.getmtime(z))
                                  .strftime("%Y-%m-%d %H:%M"))
                 for i, z in enumerate(zips, 1)]
        box(tr("bk_list_title"), lines, rgb=ACCENT, width=62)
    pause()


def delete_backup():
    zips = _backup_zip_paths()
    if not zips:
        info(tr("bk_none"))
        pause()
        return
    lines = ["%2d. %s" % (i, os.path.basename(z)) for i, z in enumerate(zips, 1)]
    lines.append("")
    lines.append(tr("bk_del_pick"))
    box(tr("bk_title"), lines, rgb=ACCENT, width=62)
    try:
        pick = ask("  " + cute("❯") + " ")
    except KeyboardInterrupt:
        p()
        return
    if not pick.isdigit() or not (1 <= int(pick) <= len(zips)):
        info(tr("cancelled"))
        return
    z = zips[int(pick) - 1]
    if not confirm(tr("pr_kill_q") + " " + os.path.basename(z), danger=True):
        info(tr("cancelled"))
        return
    try:
        os.remove(z)
        ok(tr("bk_del_done") % os.path.basename(z))
    except Exception as e:
        err(str(e))
    pause()


def backup_menu():
    while True:
        p()
        lines = [tr("bk_1"), tr("bk_2"), tr("bk_3"), tr("bk_4"), "", tr("back")]
        box(tr("bk_title"), lines, rgb=ACCENT, width=62)
        try:
            c = ask("  " + cute("❯") + " ")
        except KeyboardInterrupt:
            p()
            return
        if c == "1":
            create_backup()
        elif c == "2":
            restore_backup()
        elif c == "3":
            list_backups()
        elif c == "4":
            delete_backup()
        else:
            return


# ==================================================================== #
# 0. SETTINGS
# ==================================================================== #
def export_config():
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    fname = "sakura_config_%s.json" % stamp
    data = {
        "sakura_config": True,
        "version": VERSION,
        "exported": now_iso(),
        "uuid": PROFILE.get("uuid"),
        "lang": PROFILE.get("lang"),
        "theme": PROFILE.get("theme"),
        "tweaks": list(PROFILE.get("tweaks", [])),
        "bench_history": list(PROFILE.get("bench_history", [])),
        "cmd_log": CMD_LOG[-200:],
    }
    for path in (os.path.join(os.getcwd(), fname),
                 os.path.join(APP_DIR, fname)):
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            ok(tr("se_export_ok") % path)
            break
        except Exception:
            continue
    pause()


def import_config():
    p()
    info(tr("se_import_p"))
    try:
        path = ask("  " + cute("❯") + " ").strip('" ')
    except KeyboardInterrupt:
        p()
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not data.get("sakura_config"):
            raise ValueError("bad")
        if data.get("lang"):
            set_lang(data["lang"])
        if data.get("theme"):
            PROFILE["theme"] = data["theme"]
            set_theme(data["theme"])
        if isinstance(data.get("tweaks"), list):
            PROFILE["tweaks"] = list(data["tweaks"])
        if isinstance(data.get("bench_history"), list):
            PROFILE["bench_history"] = list(data["bench_history"])
        save_profile()
        ok(tr("se_import_ok"))
    except Exception:
        err(tr("se_import_bad"))
    pause()


def settings_menu():
    while True:
        p()
        lines = ["  1. " + tr("se_1"), "  2. " + tr("se_2"), "  3. " + tr("se_3"),
                 "  4. " + tr("se_4"), "  5. " + tr("se_5"), "  6. " + tr("se_6"),
                 "  7. " + tr("se_7"), "  8. " + tr("se_8"),
                 "  9. " + tr("se_9"), " 10. " + tr("se_10"), "", "  0. " + tr("back")]
        box(tr("se_title"), lines, rgb=ACCENT, width=62)
        try:
            c = ask("  " + cute("❯") + " ")
        except KeyboardInterrupt:
            p()
            return
        if c == "1":
            p()
            info(tr("se_lang_q"))
            try:
                a = ask("  " + cute("❯") + " ")
            except KeyboardInterrupt:
                p()
                continue
            if a == "1":
                set_lang("vi")
            elif a == "2":
                set_lang("en")
            else:
                continue
            save_profile()
            ok(tr("se_lang_ok"))
            pause()
        elif c == "2":
            names = list(THEMES.keys())
            lines2 = ["  %d. %s (%s)" % (i + 1, tr("th_" + n), n)
                      for i, n in enumerate(names)]
            box(tr("se_theme_q"), lines2, rgb=ACCENT, width=44)
            try:
                a = ask("  " + cute("❯") + " ")
            except KeyboardInterrupt:
                p()
                continue
            if a.isdigit() and 1 <= int(a) <= len(names):
                n = names[int(a) - 1]
                PROFILE["theme"] = n
                set_theme(n)
                save_profile()
                ok(tr("se_theme_ok") % tr("th_" + n))
            pause()
        elif c == "3":
            export_config()
        elif c == "4":
            import_config()
        elif c == "5":
            intro_py = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "nexus_intro.py")
            if os.path.isfile(intro_py) and sys.stdout.isatty():
                try:
                    subprocess.run([sys.executable, intro_py, "--version", VERSION])
                    clear()               # chạy xong intro -> tự clear màn hình
                except Exception:
                    pass
            elif not os.path.isfile(intro_py):
                err(tr("se_intro_none"))
                pause()
        elif c == "6":
            onboarding()
        elif c == "7":
            if confirm(tr("se_reset_warn"), danger=True):
                reset_profile()
                ok(tr("se_reset_ok"))
                pause()
                return "reset"
        elif c == "8":
            box(tr("se_8"), (tr("se_about") % VERSION).split("\n"),
                rgb=ACCENT, width=66)
            pause()
        elif c == "9":
            changelog_view()
        elif c == "10":
            check_update()
        elif c == "0":
            return None


# ==================================================================== #
# MENU CHÍNH
# ==================================================================== #
def header_line():
    if PROFILE.get("onboarding_done"):
        guest = col(C_PINK_M) + tr("guest_old") + S_R
        extra = " · " + (tr("visits_n") % max(1, PROFILE.get("visits", 1)))
    else:
        guest = col(C_PINK_L) + S_BOLD + tr("guest_new") + S_R
        extra = ""
    u = S_DIM + "%s: %s" % (tr("uuid_label"), short_uuid()) + S_R
    lg = S_DIM + "%s: %s" % (tr("lang_label"), LANG.upper()) + S_R
    tw = S_DIM + "%d %s" % (len(PROFILE.get("tweaks", [])), tr("tweaks_active")) + S_R
    bh = PROFILE.get("bench_history") or []
    sc = ("  ·  " + S_DIM + tr("hd_score") % (bh[-1].get("score", 0)) + S_R) if bh else ""
    p("  %s%s  ·  %s  ·  %s  ·  %s  ·  %s%s" % (guest, extra, u, lg, mode_badge(), tw, sc))


def main_menu():
    while True:
        clear()
        banner()
        header_line()
        rule()
        items = [("1", "m1"), ("2", "m2"), ("3", "m3"), ("4", "m4"),
                 ("5", "m5"), ("6", "m6"), ("7", "m7"), ("8", "m8"),
                 ("9", "m9"), ("0", "m0"),
                 ("A", "ma"), ("B", "mb"), ("N", "mn"), ("M", "mm"),
                 ("P", "mp"), ("R", "mr"), ("Q", "mq")]
        for num, key in items:
            c_num = col(C_PINK_D) + S_BOLD
            if num == "A":
                print("  " + col(C_PINK) + S_BOLD + "[A]" + S_R + " " +
                      col(C_PINK_D) + tr(key) + S_R + "  " +
                      col(C_YEL) + S_BOLD + tr("menu_new_badge") + S_R)
                continue
            print("  %s[%s]%s %s" % (c_num, num.rjust(2), S_R, tr(key)))
        if DRY_RUN:
            warn_box([tr("sim_mode_note")])
        rule()
        try:
            c = ask("  " + tr("prompt_cat")).strip()
        except KeyboardInterrupt:
            p()
            if not confirm(tr("mq"), danger=False):
                continue
            break
        except MenuQuit:
            p()
            break
        u = c.upper()
        try:
            if u == "1":
                dashboard()
            elif u == "2":
                cleanup_menu()
            elif u == "3":
                gaming_menu()
            elif u == "4":
                system_menu()
            elif u == "5":
                appopt_menu()
            elif u == "6":
                fixes_menu()
            elif u == "7":
                services_menu()
            elif u == "8":
                processes_menu()
            elif u == "9":
                backup_menu()
            elif u == "0":
                r = settings_menu()
                if r == "reset":
                    return "reset"
            elif u == "A":
                auto_optimize()
            elif u == "B":
                benchmark()
            elif u == "N":
                network_test()
            elif u == "M":
                live_monitor()
            elif u == "P":
                export_report()
            elif u == "R":
                act = PROFILE.get("tweaks", [])
                if not act:
                    info(tr("revert_none"))
                    pause()
                    continue
                if not confirm(tr("revert_all_q") % len(act)):
                    info(tr("cancelled"))
                    continue
                for tid in act:
                    if tid in TWEAK_BY_ID:
                        for stp in TWEAK_BY_ID[tid]["revert"]:
                            run_step(stp)
                PROFILE["tweaks"] = []
                save_profile()
                ok(tr("revert_all_ok") % len(act))
                pause()
            elif u == "Q":
                break
            else:
                err(tr("invalid"))
        except MenuQuit:
            if EOF_HIT:
                p()
                break
        except KeyboardInterrupt:
            p()
            info(tr("ctrlc_back"))
            time.sleep(0.4)
    if EOF_HIT:
        pw(C_GRY, tr("eof_exit"))
    p()
    pw(C_PINK_M, "  " + tr("bye"))
    p()


# ==================================================================== #
# SELFTEST — tự kiểm tra toàn bộ module (chạy được trên mọi OS)
# ==================================================================== #
def selftest():
    global DRY_RUN
    DRY_RUN = True
    results = []

    def check(name, fn):
        try:
            fn()
            results.append((name, True, ""))
        except Exception as e:
            results.append((name, False, str(e)))

    check("i18n keys vi+en", lambda: [None for k, v in T.items()
                                      if not ("vi" in v and "en" in v)]
          and (_ for _ in ()).throw(AssertionError("missing langs")))
    check("profile+uuid", lambda: (load_profile(), save_profile()))
    check("dashboard render", render_dashboard)
    check("cleanup scan", lambda: scan_cleanup())
    check("tweak apply g2 (sim)", lambda: run_step(TWEAK_BY_ID["g2"]["apply"][0]))
    check("tweak revert g2 (sim)", lambda: run_step(TWEAK_BY_ID["g2"]["revert"][0]))
    check("tweak apply g1 (sim)", lambda: run_step(TWEAK_BY_ID["g1"]["apply"][0]))
    check("fix screenshot (sim)", lambda: ps("Get-AppxPackage Microsoft.ScreenSketch"))
    check("services query (sim)", lambda: svc_status("SysMain"))
    check("processes list", lambda: top_procs(5))
    check("startup entries", _startup_entries)
    check("backup create", create_backup_dry)
    # --- v5.0.0 UPDATE BÁ ---
    check("pet mood", lambda: pet_face(50.0, 50.0))
    check("bench cpu block", lambda: _bench_cpu_block(10000, 11000))
    check("ping parse (win EN)", lambda: (_parse_ping(_PING_SAMPLE)
          or (_ for _ in ()).throw(AssertionError("no times"))))
    check("ping parse (win VI)", lambda: (_parse_ping("Thời gian=25ms TTL=57")
          or (_ for _ in ()).throw(AssertionError("no times"))))
    check("auto plan", _auto_plan)
    check("report build", build_report)
    check("changelog data", lambda: CHANGELOG if len(CHANGELOG) >= 3
          else (_ for _ in ()).throw(AssertionError("short")))
    check("ver compare", lambda: None if _ver_cmp("5.0.1", "5.0.0") > 0
          and _ver_cmp("5.0.0", "5.0.0") == 0
          else (_ for _ in ()).throw(AssertionError("cmp")))

    p()
    rule()
    npass = sum(1 for _n, okk, _e in results if okk)
    lines = []
    for nm, okk, e in results:
        mark = (col(C_GRN) + "PASS" + S_R) if okk else (col(C_RED) + "FAIL" + S_R)
        lines.append("%-28s %s  %s" % (nm, mark, (S_DIM + e + S_R) if e else ""))
    box("SELFTEST %d/%d" % (npass, len(results)), lines, rgb=C_GRN if npass == len(results) else C_RED, width=66)
    return 0 if npass == len(results) else 1


def create_backup_dry():
    """Tạo backup không pause (dùng cho selftest)."""
    global _PAUSE_OFF
    _PAUSE_OFF = True
    try:
        create_backup()
    finally:
        _PAUSE_OFF = False


_PAUSE_OFF = False


# ==================================================================== #
# MAIN
# ==================================================================== #
def maybe_play_intro(first_run):
    if ARGS.no_intro or not sys.stdout.isatty():
        return
    intro_py = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nexus_intro.py")
    if not os.path.isfile(intro_py):
        return
    if first_run or PROFILE.get("replay_intro_pending"):
        try:
            subprocess.run([sys.executable, intro_py, "--version", VERSION])
            clear()                       # chạy xong intro -> tự clear màn hình
            PROFILE["replay_intro_pending"] = False
            save_profile()
        except Exception:
            pass


def main():
    global ARGS, DRY_RUN, NOCOLOR, ASCII_UI, LANG
    ap = argparse.ArgumentParser(
        description="SAKURA TOOL — NEXUS Optimizer (CMD edition) v" + VERSION)
    ap.add_argument("--lang", choices=("vi", "en"), help="ép ngôn ngữ VI/EN")
    ap.add_argument("--dry-run", action="store_true", help="chỉ mô phỏng, không đổi gì")
    ap.add_argument("--selftest", action="store_true", help="tự kiểm tra toàn module")
    ap.add_argument("--reset-profile", action="store_true", help="quay về người dùng mới")
    ap.add_argument("--no-color", action="store_true", help="tắt màu ANSI")
    ap.add_argument("--ascii", action="store_true", help="chỉ dùng ký tự ASCII")
    ap.add_argument("--no-intro", action="store_true", help="không chơi intro animation")
    ap.add_argument("--action", choices=("auto", "bench", "ping", "report",
                                         "monitor", "clean", "info"),
                    help="chạy 1 hành động rồi thoát (không vào menu)")
    ap.add_argument("--yes", action="store_true",
                    help="tự động xác nhận MỌI câu hỏi (cẩn thận!) -- dùng kèm --action")
    ap.add_argument("--version", action="version", version="Sakura Tool " + VERSION)
    ARGS = ap.parse_args()

    setup_console()
    NOCOLOR = ARGS.no_color
    ASCII_UI = ARGS.ascii
    # tính lại các chuỗi màu sau khi biết NOCOLOR
    globals()["S_R"]    = "" if NOCOLOR else ESC + "0m"
    globals()["S_BOLD"] = "" if NOCOLOR else ESC + "1m"
    globals()["S_DIM"]  = "" if NOCOLOR else ESC + "2m"
    globals()["S_IT"]   = "" if NOCOLOR else ESC + "3m"

    DRY_RUN = ARGS.dry_run or not IS_WIN
    first = load_profile()
    if ARGS.reset_profile:
        reset_profile()
        first = load_profile()
        ok(tr("se_reset_ok"))
    LANG = ARGS.lang or PROFILE.get("lang") or LANG
    PROFILE["lang"] = LANG
    set_theme(PROFILE.get("theme") or "sakura")

    try:
        if ARGS.selftest:
            sys.exit(selftest())
        maybe_play_intro(first)
        p()
        banner()
        if ARGS.action:
            a = ARGS.action
            if a == "auto":
                auto_optimize()
            elif a == "bench":
                benchmark()
            elif a == "ping":
                network_test()
            elif a == "report":
                export_report()
            elif a == "monitor":
                live_monitor()
            elif a == "clean":
                quick_clean()
            elif a == "info":
                render_dashboard()
                pet_line()
            save_profile()
            return
        if first:
            set_language_flow()
            cont = onboarding()
            PROFILE["onboarding_done"] = bool(cont)
            PROFILE["visits"] = 1
            save_profile()
            pw(C_GRN, "  ✔ " + tr("ob_saved"))
            time.sleep(0.6)
        else:
            PROFILE["visits"] = int(PROFILE.get("visits", 0)) + 1
            save_profile()
        r = main_menu()
        if r != "reset":
            save_profile()
    except MenuQuit:
        pw(C_GRY, tr("eof_exit"))
        save_profile()
    except KeyboardInterrupt:
        p()
        pw(C_PINK_M, "  " + tr("bye"))
        save_profile()
    except BrokenPipeError:
        try:
            sys.stdout.close()
        except Exception:
            pass
        sys.exit(0)


if __name__ == "__main__":
    main()
