#!/usr/bin/env bash
# Claude Code 插件汉化 - macOS / Linux 启动器
cd "$(dirname "$0")"

if command -v python3 >/dev/null 2>&1; then
    python3 cc_zh_cn.py
elif command -v python >/dev/null 2>&1; then
    python cc_zh_cn.py
else
    echo
    echo "[错误] 未检测到 Python 3。"
    echo
    echo "请先安装 Python 3:"
    echo "  macOS:   brew install python3   或访问 https://www.python.org/downloads/"
    echo "  Linux:   sudo apt install python3   (Debian/Ubuntu)"
    echo "           sudo dnf install python3   (Fedora)"
    echo
    exit 1
fi
