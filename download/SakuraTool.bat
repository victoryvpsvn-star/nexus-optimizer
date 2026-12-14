@echo off
rem ============================================================
rem  SAKURA TOOL - NEXUS OPTIMIZER (CMD edition) v5.0.0 "UPDATE BA"
rem  Launcher cho Windows: chay intro + tool trong cung cua so
rem  Cach dung: double-click file nay, hoac:
rem     SakuraTool.bat                 -> mo tool (menu 1-9 + A/B/N/M/P)
rem     SakuraTool.bat --selftest      -> tu kiem tra 20 module
rem     SakuraTool.bat --lang en       -> ep tieng Anh
rem     SakuraTool.bat --dry-run       -> chi mo phong, khong doi gi
rem     SakuraTool.bat --action auto   -> AUTO-OPTIMIZE 1 phim roi thoat
rem     SakuraTool.bat --action bench  -> do SAKURA SCORE roi thoat
rem     SakuraTool.bat --action ping   -> do ping / DNS roi thoat
rem     SakuraTool.bat --action report -> xuat report .txt roi thoat
rem     SakuraTool.bat --action clean --yes -> don nhanh, khong hoi
rem  (auto | bench | ping | report | monitor | clean | info)
rem ============================================================
setlocal EnableExtensions
title SAKURA TOOL - NEXUS OPTIMIZER v5.0.0
cd /d "%~dp0"

where python >nul 2>nul
if not errorlevel 1 (
    python "sakura_cmd.py" %*
    goto :end
)
where py >nul 2>nul
if not errorlevel 1 (
    py "sakura_cmd.py" %*
    goto :end
)

echo [!] Khong tim thay Python trong PATH.
echo     Cai Python tai https://www.python.org/downloads/
echo     Nho tick "Add Python to PATH" khi cai.
pause
exit /b 1

:end
if errorlevel 1 pause
endlocal
