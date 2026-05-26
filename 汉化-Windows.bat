@echo off
REM Claude Code Localization Launcher (Windows)
REM Keep this .bat ASCII-only to avoid encoding issues on Chinese Windows.
REM All localized messages are printed by the Python script after chcp 65001.

chcp 65001 >nul 2>&1
cd /d "%~dp0"

where python >nul 2>&1
if not errorlevel 1 (
    python cc_zh_cn.py
    goto :end
)

where py >nul 2>&1
if not errorlevel 1 (
    py cc_zh_cn.py
    goto :end
)

echo.
echo [ERROR] Python not found.
echo.
echo Please install Python 3.8 or later from:
echo     https://www.python.org/downloads/
echo.
echo During install, check "Add Python to PATH".
echo.

:end
echo.
pause
