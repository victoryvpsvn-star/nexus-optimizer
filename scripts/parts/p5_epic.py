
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
