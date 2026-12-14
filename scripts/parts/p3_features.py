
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
