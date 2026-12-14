# SAKURA TOOL — NEXUS OPTIMIZER (CMD edition) v5.0.0 "UPDATE BÁ"

Đa-tool tối ưu Windows chạy bằng **dòng lệnh**, chủ đề Sakura hồng, bo góc
tròn. Thuần Python standard library — **không cần cài gì thêm** ngoài Python.

## Cách chạy

1. Cài Python (tại [python.org](https://www.python.org/downloads/), nhớ tick
   *"Add Python to PATH"*).
2. Double-click `SakuraTool.bat` — hoặc mở CMD trong thư mục này:

```
python sakura_cmd.py
```

3. Lần đầu chạy: tool hỏi ngôn ngữ **Tiếng Việt / English**, chơi intro
   hướng dẫn (chạy xong intro **tự clear màn hình** để vào menu sạch sẽ),
   lưu trạng thái theo **UUID của máy** (người mới / người cũ).

## Danh mục chính (1-9)

| Phím | Chức năng |
| ---- | --------- |
| 1 | Tổng quan — Dashboard CPU / RAM / Disk |
| 2 | Dọn dẹp — Disk + RAM CÙNG LÚC |
| 3 | Gaming Mode — power plan, Game DVR, HAGS, network... |
| 4 | Tinh chỉnh — telemetry, quảng cáo, hiển thị... |
| 5 | App Optimizer — khởi động, cache app, DNS, ưu tiên |
| 6 | Fixes — sửa SCREENSHOT, mạng, Windows Update, Store, SFC/DISM |
| 7 | Dịch vụ — Windows Services + preset gaming |
| 8 | Tiến trình — xem / kill / đổi ưu tiên |
| 9 | **Backup && Restore** — tạo backup / dùng backup |
| 0 | Settings — ngôn ngữ, theme, xuất/nhập config, changelog, check update |
| R | Revert nhanh toàn bộ tweak đã áp dụng |
| Q | Thoát |

## ★ Phím đặc biệt (mới ở v5.0.0)

| Phím | Chức năng |
| ---- | --------- |
| **A** | **AUTO-OPTIMIZE (Mode BÁ)** — 1 phím: giải phóng RAM + dọn an toàn + áp toàn bộ tweak mức nguy hiểm thấp chưa bật. Hỏi trước, không đụng Recycle Bin / Prefetch / file cá nhân |
| **B** | **BENCHMARK** — SAKURA SCORE 0-1000 (CPU + RAM + Disk), xếp hạng Đồng → Huyền thoại Sakura, lưu lịch sử 10 lần gần nhất |
| **N** | **NETWORK TEST** — ping 4 lần × 6 máy chủ (Cloudflare/Google/Quad9/GitHub), gợi ý DNS nhanh nhất |
| **M** | **LIVE MONITOR** — dashboard tự refresh 1.5s/lần + mascot Sakura phản ứng theo tải máy |
| **P** | **EXPORT REPORT** — xuất báo cáo hệ thống đầy đủ ra file `.txt` |

Mascot Sakura: `(◕‿◕)❀` vui khi máy mát, `(">_<")` hot khi CPU/RAM đئo —
mascot đứng cùng bro trong LIVE MONITOR.

## Chạy nhanh bằng CLI (không cần vào menu)

```
python sakura_cmd.py --action auto      # AUTO-OPTIMIZE rồi thoát
python sakura_cmd.py --action bench     # đo SAKURA SCORE rồi thoát
python sakura_cmd.py --action ping      # đo ping rồi thoát
python sakura_cmd.py --action report    # xuất report rồi thoát
python sakura_cmd.py --action clean     # dọn nhanh (RAM + temp an toàn)
python sakura_cmd.py --action info      # xem dashboard 1 lần
python sakura_cmd.py --action clean --yes   # KHÔNG hỏi xác nhận (cẩn thận!)
```

`--yes` tự động đồng ý **mọi** câu hỏi — chỉ dùng khi bro hiểu mình đang làm gì.

## Cảnh báo (đọc trước khi dùng!)

- Tool **đụng vào registry / services / tiến trình**. Mọi việc nguy hiểm đều
  có cảnh báo đỏ; việc rủi ro cao nhất bắt gõ `YES`.
- **Nên tạo backup (mục 9) trước** khi áp tweak lần đầu. Revert nhanh = phím `R`.
- Tweak mức `med/high` có thể đổi hành vi Windows (Hibernate, app nền,
  telemetry...). Muốn về cũ: chọn lại tweak đó và revert, hoặc phím `R`.
- Tweak một số mục cần **quyền Admin** — chạy `.bat` bằng Run as administrator
  để đầy đủ. Không có Admin: một số lệnh sẽ bị Windows từ chối (tool vẫn chạy).
- Restart Explorer hoặc khởi động lại máy để một số tweak ăn hoàn toàn.

## Mode SIM (dry-run)

- Chạy `--dry-run` hoặc chạy trên máy không phải Windows: tool chỉ **in lệnh**
  sẽ chạy, không đổi gì cả — dùng để xem trước an toàn.
- Đang SIM sẽ thấy badge `[SIM dry-run]` trên đầu menu + cảnh báo đỏ.

## Tính năng khác

- **Người mới / người cũ**: lưu theo UUID máy trong
  `%APPDATA%\SakuraTool\sakura_profile.json` — machine khác = người mới,
  sẽ được hỏi ngôn ngữ + intro.
- **Settings**: đổi ngôn ngữ, 4 theme (Sakura/Rose/Lavender/Sky),
  **xuất/nhập config** JSON (chuyển máy, chia sẻ bộ tweak),
  xem CHANGELOG, kiểm tra update từ GitHub Releases.
- `--selftest` — tự kiểm tra 20 module (chạy được ở mọi OS).
- `--reset-profile` — quay về trạng thái "người mới".
- `--ascii` / `--no-color` — cho terminal cũ.
- Intro animation: `python nexus_intro.py` (hoặc để tool tự chơi) —
  chạy xong intro **tự clear màn hình**, không phải bấm gì thêm.

## File trong gói

| File | Vai trò |
| ---- | ------- |
| `SakuraTool.bat` | Launcher Windows (double-click) |
| `sakura_cmd.py` | Tool chính (v5.0.0) |
| `nexus_intro.py` | Intro animation sakura |
