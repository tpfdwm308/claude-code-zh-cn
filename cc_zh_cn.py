#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Claude Code 插件汉化工具 (跨平台)

支持: VS Code / VS Code Insiders / Cursor
平台: Windows / macOS / Linux

用法:
    python cc_zh_cn.py            # 交互式菜单
    python cc_zh_cn.py apply      # 直接应用汉化
    python cc_zh_cn.py restore    # 还原英文
    python cc_zh_cn.py status     # 查看当前状态
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

# ============================================================
# 翻译表
# ============================================================
# 格式: (英文原文, 中文译文, 预期出现次数)
# 如果实际出现次数不等于预期, 该条会被跳过 (兼容未来插件版本变化)。
TRANSLATIONS = [
    # ---- 命令菜单 (/ 菜单) ----
    ('"Filter actions…"',               '"筛选操作…"',                      1),
    ('"Clear conversation"',            '"清空对话"',                       1),
    ('"Mention file from this project…"', '"提及此项目中的文件…"',        1),
    ('"Switch model…"',                 '"切换模型…"',                      1),
    ('"Extra high"',                    '"极高"',                           1),
    ('"Account & usage…"',              '"账户与用量…"',                    1),
    ('"Upload from computer"',          '"从电脑上传"',                     1),
    ('"Add context"',                   '"添加上下文"',                     1),
    ('"Context"',                       '"上下文"',                         12),
    ('"Model"',                         '"模型"',                           7),
    ('"Effort"',                        '"强度"',                           2),
    ('"Rewind"',                        '"回退"',                           2),

    # ---- 模式选择器 ----
    ('"Modes"',                         '"模式"',                           1),
    ('" to switch"',                    '" 切换"',                          1),
    ('"Ask before edits"',              '"编辑前询问"',                     1),
    ('"Edit automatically"',            '"自动编辑"',                       1),
    ('"Plan mode"',                     '"计划模式"',                       1),
    ('"Claude will ask for approval before making each edit"',
     '"Claude 会在每次编辑前请求批准"', 1),
    ('"Claude will edit your selected text or the whole file"',
     '"Claude 会编辑你选中的文本或整个文件"', 1),
    ('"Claude will explore the code and present a plan before editing"',
     '"Claude 会先探索代码并在编辑前给出计划"', 1),
    ('label:"Auto mode"',               'label:"自动模式"',                 1),
    ('"Claude will automatically choose the best permission mode for each task"',
     '"Claude 会为每个任务自动选择最佳权限模式"', 1),
    ('label:"Bypass permissions"',      'label:"跳过权限确认"',             1),
    ('"Claude will not ask for approval before running potentially dangerous commands"',
     '"Claude 在执行潜在危险命令前不会请求批准"', 1),

    # ---- 权限确认弹窗 ----
    ('"Allow this bash command?"',      '"允许执行此 bash 命令?"',          1),
    ('placeholder:"Tell Claude what to do instead"',
     'placeholder:"告诉 Claude 改为做什么"', 1),
    ('"Esc to cancel"',                 '"按 Esc 取消"',                    1),

    # ---- 上下文菜单子项 ----
    ('"Attach file…"',                  '"附加文件…"',                      1),
    ('"Attach files from your computer"', '"从电脑附加文件"',               1),
    ('label:"Thinking",',               'label:"思考",',                    1),

    # ---- 登录页 ----
    ('"Claude.ai Subscription"',        '"Claude.ai 订阅"',                 1),
    ('"Use your Claude Pro, Team, or Enterprise subscription"',
     '"使用你的 Claude Pro、Team 或 Enterprise 订阅"', 2),
    ('"Anthropic Console"',             '"Anthropic 控制台"',               2),
    ('"Pay for API usage through your Console account"',
     '"通过 Console 账户按 API 用量付费"', 1),
    ('"Bedrock, Foundry, or Vertex"',   '"Bedrock、Foundry 或 Vertex"',     1),
    ('"How do you want to log in?"',    '"你想用哪种方式登录?"',            1),
    ('"Claude Code can be used with your Claude subscription or billed based on API usage through your Console account."',
     '"Claude Code 可以使用你的 Claude 订阅,也可以通过 Console 账户按 API 用量计费。"', 1),
    ('"Instructions on how to use API keys or third-party providers."',
     '"如何使用 API 密钥或第三方提供商的说明。"', 1),
    ('"Prefer the terminal experience?"', '"更喜欢终端体验?"',              1),
    ('"Run "',                          '"运行 "',                          1),
    ('" in terminal"',                  '""',                               1),

    # ---- 会话历史 ----
    ('"Search sessions…"',              '"搜索会话…"',                      1),
    ('"Untitled"',                      '"未命名"',                         5),
    ('"Tired of repeating yourself? Tell Claude to remember what you’ve told it using CLAUDE.md."',
     '"厌倦了重复说明?让 Claude 通过 CLAUDE.md 记住你说过的内容。"', 1),

    # ---- 强度等级标签 ----
    ('low:"Low"',                       'low:"低"',                         1),
    ('medium:"Medium"',                 'medium:"中"',                      1),
    ('high:"High"',                     'high:"高"',                        1),
    ('max:"Max"',                       'max:"最高"',                       1),

    # ---- 账户/用量面板 ----
    ('"Account"',                       '"账户"',                           1),
    ('"Usage"',                         '"用量"',                           2),
    ('"Email"',                         '"邮箱"',                           1),
    ('"Auth method"',                   '"认证方式"',                       1),
    ('"Organization"',                  '"组织"',                           1),
    ('"Tokens"',                        '"Token 数"',                        1),
    ('label:"Plan"',                    'label:"套餐"',                     1),
    ('"Resets "',                       '"重置于 "',                        1),

    # ---- 输入框 placeholder (3 种状态) ----
    (' to focus or unfocus Claude',     ' 切换 Claude 焦点',                1),
    (' to attach selected text',        ' 附加选中文本',                    1),
    ('"Ask Claude to edit…"',           '"让 Claude 编辑…"',                1),
    ('"Queue another message…"',        '"排队下一条消息…"',                1),

    # ---- 空对话页面的随机欢迎提示 ----
    ('Type /model to pick the right tool for the job.',
     '输入 /model 为任务挑选合适的工具。', 2),
    ('"What to do first? Ask about this codebase or we can start writing code."',
     '"先做什么?可以问我关于这个代码库的问题,也可以直接开始写代码。"', 1),
    ('"// TODO: Everything. Let’s start."',
     '"// TODO: 一切。开始吧。"', 1),
    ('"Ready to code?"',                '"准备好写代码了吗?"',              1),
    ("\"Let's write something worth deploying.\"",
     '"写点值得部署的东西吧。"', 1),
    ('"Make a CLAUDE.md file for instructions Claude will read every single time."',
     '"建一个 CLAUDE.md 文件,Claude 每次都会读取里面的说明。"', 1),
    ('"Press"',                         '"按"',                             1),
    ('"to automatically approve code edits"', '"自动批准代码编辑"',         1),
    ('"Highlight any text and press"',  '"选中任意文本,按"',                1),
    ('"to chat about it"',              '"对其提问"',                       1),
    ('"Use Claude Code in the terminal to configure MCP servers. They’ll work here, too!"',
     '"在终端运行 Claude Code 来配置 MCP 服务器,在这里也能用!"', 1),
    ('"Use planning mode to talk through big changes before a commit. Press"',
     '"用规划模式在提交前讨论大改动。按"', 1),
    ('"to cycle between modes."',       '"在模式间切换。"',                 1),
    ('"You’ve come to the absolutely right place!"',
     '"你来对地方了!"', 1),

    # ---- 命令菜单分组标题 (key 与显示一致, 必须全部替换) ----
    ('"Customize"',                     '"自定义"',                         6),
    ('"Slash Commands"',                '"斜杠命令"',                       4),
    ('"Settings"',                      '"设置"',                           5),
    ('"Support"',                       '"支持"',                           4),

    # ---- /菜单 - 自定义 (Customize) 子项 ----
    ('label:"Toggle fast mode"',        'label:"切换快速模式"',             1),
    ('"Toggle fast mode for faster responses (Opus only)"',
     '"开启快速模式,获得更快响应 (仅 Opus)"', 1),
    ('config:{label:"Output styles"',   'config:{label:"输出样式"',         1),
    ('menuDescription:"Change response formatting style"',
     'menuDescription:"更改回复的格式样式"', 1),
    ('agents:{label:"Agents"',          'agents:{label:"智能体"',           1),
    ('menuDescription:"Configure custom agents"',
     'menuDescription:"配置自定义智能体"', 1),
    ('hooks:{label:"Hooks"',            'hooks:{label:"钩子"',              1),
    ('menuDescription:"Set up event hooks"',
     'menuDescription:"配置事件钩子"',   1),
    ('memory:{label:"Memory"',          'memory:{label:"记忆"',             1),
    ('menuDescription:"Manage Claude\'s memory"',
     'menuDescription:"管理 Claude 的记忆"', 1),
    ('permissions:{label:"Permissions"',
     'permissions:{label:"权限"',       1),
    ('menuDescription:"Manage permission settings"',
     'menuDescription:"管理权限设置"',   1),
    ('label:"MCP servers"',             'label:"MCP 服务器"',               1),
    ('title:"MCP servers"',             'title:"MCP 服务器"',               1),
    ('"Configure Model Context Protocol servers"',
     '"配置 Model Context Protocol 服务器"', 1),
    ('"Loading MCP servers…"',          '"正在加载 MCP 服务器…"',           1),
    ('"No MCP servers configured."',    '"未配置 MCP 服务器。"',            1),
    ('plugins:{label:"Plugins"',        'plugins:{label:"插件"',            1),
    ('menuDescription:"Install and manage plugins"',
     'menuDescription:"安装并管理插件"', 1),
    ('label:"Manage plugins"',          'label:"管理插件"',                 1),
    ('"Install, enable, or disable plugins"',
     '"安装、启用或禁用插件"',           1),
    ('label:"Open Claude in Terminal"', 'label:"在终端打开 Claude"',        1),
    ('"Open a new Claude instance in the Terminal"',
     '"在终端打开一个新的 Claude 实例"', 1),

    # ---- /菜单 - 设置 (Settings) 子项 ----
    ('label:"Switch account"',          'label:"切换账户"',                 1),
    ('"Log in with a different account"',
     '"使用其他账户登录"',               2),
    ('label:"General config…"',         'label:"通用设置…"',                1),
    ('"Open Claude Code Extension configuration"',
     '"打开 Claude Code 扩展设置"',     1),

    # ---- /菜单 - 支持 (Support) 子项 ----
    ('label:"View help docs"',          'label:"查看帮助文档"',             1),
    ('"Open help documentation"',       '"打开帮助文档"',                   1),
    ('"Report a problem"',              '"反馈问题"',                       1),

    # ---- 在终端继续配置 - 对话框标题与说明 ----
    ('"Continue in Terminal to manage plugins?"',
     '"在终端继续管理插件?"',           1),
    ('"After installing plugins, reload this extension to use them here."',
     '"安装插件后,重新加载此扩展即可在这里使用。"', 1),
    ('"Continue in Terminal to change output style?"',
     '"在终端继续修改输出样式?"',       1),
    ('"Output style is set via /config. After changing it in Terminal and reloading this extension, you\'ll be able to use it here."',
     '"输出样式通过 /config 设置。在终端修改后重新加载此扩展即可在这里使用。"', 1),
    ('"Continue in Terminal to configure agents?"',
     '"在终端继续配置智能体?"',         1),
    ('"Once agents are configured in Terminal, you can reload this extension and ask Claude to use them here."',
     '"在终端配置好智能体后,重新加载此扩展即可让 Claude 在这里使用。"', 1),
    ('"Continue in Terminal to configure hooks?"',
     '"在终端继续配置钩子?"',           1),
    ('"Once hooks are configured in this repository, they\'ll be active in your IDE, too."',
     '"在该仓库配置好钩子后,IDE 中也会生效。"', 1),
    ('"Continue in Terminal to edit memory?"',
     '"在终端继续编辑记忆?"',           1),
    ('"Once configured, memories will be picked up by Claude Code here in your IDE."',
     '"配置完成后,Claude Code 会在你的 IDE 中读取这些记忆。"', 1),
    ('"Continue in Terminal to manage permissions?"',
     '"在终端继续管理权限?"',           1),
    ('"Permission settings are shared between Terminal and this IDE."',
     '"权限设置在终端与此 IDE 之间共享。"', 1),
    ('"Terminal opened"',               '"已打开终端"',                     1),
    ('"Refresh and continue"',          '"刷新并继续"',                     1),
    ('"Continue without refreshing"',   '"不刷新,继续"',                    1),
    ('"Continue in Terminal"',          '"在终端继续"',                     1),
    ('"Never mind"',                    '"取消"',                           2),

    # ---- 权限确认弹窗 - 标题 ----
    ('"Make this edit to"',             '"应用此编辑到"',                   1),
    ('"Allow reading from"',            '"允许读取"',                       1),
    ('"Allow write to"',                '"允许写入"',                       1),
    ('"Allow glob search in"',          '"允许 glob 搜索"',                 1),
    ('"Allow this glob command"',       '"允许此 glob 命令"',               1),
    ('"Allow grep in"',                 '"允许 grep 搜索"',                 1),
    ('"Allow this grep command"',       '"允许此 grep 命令"',               1),
    ('"Allow searching in"',            '"允许搜索"',                       1),
    ('"Allow this search"',             '"允许此搜索"',                     1),
    ('"Use skill"',                     '"使用技能"',                       1),
    ('"Accept this plan?"',             '"接受此计划?"',                    1),
    ('"Continue planning"',             '"继续规划"',                       1),

    # ---- 权限确认弹窗 - 按钮文本 ----
    ('H1="Yes"',                        'H1="是"',                          1),
    ('_1="No"',                         '_1="否"',                          1),
    ('"Yes, and auto-accept"',          '"是,并自动接受后续"',              1),
    ('"Submit answers"',                '"提交答案"',                       1),
    ('"Send feedback and keep planning"',
     '"发送反馈并继续规划"',             1),
    ('"No, keep planning"',             '"否,继续规划"',                    1),
    ('"Yes, and don\'t ask again"',     '"是,且不再询问"',                  4),
    ('"Yes, allow all edits this session"',
     '"是,允许本会话所有编辑"',         1),
    ('"Yes, return to normal mode"',    '"是,返回普通模式"',                1),

    # ---- 权限确认弹窗 - 复合按钮文本 (JSX 片段拼接) ----
    ('"Yes, allow "',                   '"是,允许 "',                       3),
    ('"Yes, allow access to "',         '"是,允许访问 "',                   2),
    ('" for ",z',                       '" 用于 ",z',                       2),
    ('" and ",Q',                       '" 和 ",Q',                         2),
    ('" for"," "',                      '" 用于"," "',                      1),
    ('"more for "',                     '"项,用于 "',                       1),
    ('" directories for"',              '" 个目录,用于"',                   1),

    # ---- 权限作用域文案 (eN0 映射) ----
    ('localSettings:"this project (just you)"',
     'localSettings:"本项目 (仅你)"',   1),
    ('userSettings:"all projects"',     'userSettings:"所有项目"',          1),
    ('projectSettings:"this project (shared)"',
     'projectSettings:"本项目 (共享)"', 1),
    ('session:"this session"',          'session:"本会话"',                 1),
]


# ============================================================
# 自动定位 Claude Code 插件
# ============================================================
def find_extensions() -> list[Path]:
    """搜索所有可能的 Claude Code 安装位置 (VS Code / Insiders / Cursor)。"""
    home = Path.home()
    bases = [
        home / ".vscode" / "extensions",
        home / ".vscode-insiders" / "extensions",
        home / ".vscode-oss" / "extensions",
        home / ".cursor" / "extensions",
        home / ".windsurf" / "extensions",
    ]
    found: list[Path] = []
    for base in bases:
        if base.is_dir():
            for child in base.glob("anthropic.claude-code-*"):
                if (child / "webview" / "index.js").is_file():
                    found.append(child)
    return sorted(set(found))


def webview_paths(ext: Path) -> tuple[Path, Path]:
    """返回 (index.js, index.js.bak) 路径。"""
    js = ext / "webview" / "index.js"
    bak = ext / "webview" / "index.js.bak"
    return js, bak


# ============================================================
# 三个操作: apply / restore / status
# ============================================================
def apply(ext: Path) -> int:
    js, bak = webview_paths(ext)

    if not bak.exists():
        shutil.copy2(js, bak)
        print(f"[备份] 已生成: {bak.name}")
    else:
        shutil.copy2(bak, js)
        print(f"[备份] 检测到已有备份,先从备份还原再汉化 (保证可重复执行)")

    data = js.read_text(encoding="utf-8")

    applied = 0
    skipped: list[tuple[str, int, int]] = []
    for needle, repl, expected in TRANSLATIONS:
        actual = data.count(needle)
        if actual == expected and expected > 0:
            data = data.replace(needle, repl)
            applied += 1
        else:
            skipped.append((needle, expected, actual))

    js.write_text(data, encoding="utf-8")

    print(f"\n[完成] 应用 {applied} 处,跳过 {len(skipped)} 处")
    if skipped:
        print("\n[跳过的字符串 - 可能是插件版本已变化]:")
        for n, e, a in skipped[:8]:
            preview = n if len(n) <= 60 else n[:57] + "..."
            print(f"  expected={e} actual={a}  {preview}")
        if len(skipped) > 8:
            print(f"  ... 还有 {len(skipped) - 8} 条")
        print("\n(跳过的不会影响已应用的汉化,只是这几条对当前插件版本失效。)")

    print("\n下一步: 在 VS Code 中按 Ctrl+Shift+P,运行 'Developer: Reload Window'")
    return 0


def restore(ext: Path) -> int:
    js, bak = webview_paths(ext)
    if not bak.exists():
        print(f"[错误] 找不到备份文件: {bak}")
        print("       该插件没有被本工具汉化过 (或备份已被删除)。")
        return 1
    shutil.copy2(bak, js)
    print(f"[还原] 已从 {bak.name} 还原 {js.name}")
    print("\n下一步: 在 VS Code 中按 Ctrl+Shift+P,运行 'Developer: Reload Window'")
    return 0


def status(ext: Path) -> int:
    js, bak = webview_paths(ext)
    print(f"插件目录: {ext}")
    print(f"index.js:     {js.stat().st_size:,} 字节")
    if bak.exists():
        print(f"index.js.bak: {bak.stat().st_size:,} 字节 (已备份)")
    else:
        print("index.js.bak: 不存在 (从未被汉化过)")

    sample_zh = "切换 Claude 焦点"
    data = js.read_text(encoding="utf-8")
    if sample_zh in data:
        print("\n当前状态: 已汉化")
    else:
        print("\n当前状态: 原版英文")
    return 0


# ============================================================
# CLI 入口
# ============================================================
def pick_extension(found: list[Path]) -> Path | None:
    if not found:
        print("[错误] 未找到 Claude Code 插件。")
        print("\n  请先在 VS Code / Cursor 中安装 Claude Code 扩展:")
        print("    https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code")
        return None
    if len(found) == 1:
        return found[0]
    print("找到多个 Claude Code 安装,请选择:")
    for i, p in enumerate(found, 1):
        print(f"  {i}. {p}")
    while True:
        choice = input(f"\n编号 (1-{len(found)}, 默认 1): ").strip() or "1"
        if choice.isdigit() and 1 <= int(choice) <= len(found):
            return found[int(choice) - 1]
        print("无效输入,请重新选择。")


def interactive(ext: Path) -> int:
    print()
    print("请选择操作:")
    print("  1. 应用汉化")
    print("  2. 还原英文")
    print("  3. 查看当前状态")
    print("  4. 退出")
    while True:
        choice = input("\n编号 (默认 1): ").strip() or "1"
        if choice == "1":
            return apply(ext)
        if choice == "2":
            return restore(ext)
        if choice == "3":
            return status(ext)
        if choice == "4":
            print("已退出")
            return 0
        print("无效输入,请重新选择。")


def main(argv: list[str]) -> int:
    print("=" * 50)
    print(" Claude Code 插件汉化工具")
    print("=" * 50)

    found = find_extensions()
    ext = pick_extension(found)
    if ext is None:
        return 1
    print(f"\n目标: {ext}")

    if len(argv) > 1:
        cmd = argv[1].lower()
        if cmd in ("apply", "install", "汉化"):
            return apply(ext)
        if cmd in ("restore", "uninstall", "还原"):
            return restore(ext)
        if cmd == "status":
            return status(ext)
        print(f"[错误] 未知命令: {cmd}")
        print("可用: apply / restore / status (不带参数则进入交互菜单)")
        return 2
    return interactive(ext)


if __name__ == "__main__":
    try:
        if sys.platform == "win32":
            try:
                sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
            except Exception:
                pass
        sys.exit(main(sys.argv))
    except KeyboardInterrupt:
        print("\n已中断")
        sys.exit(130)
