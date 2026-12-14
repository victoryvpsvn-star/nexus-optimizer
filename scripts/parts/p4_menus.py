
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
