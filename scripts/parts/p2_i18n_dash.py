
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
