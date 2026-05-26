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

    # ---- Fork / Rewind 下拉菜单 ----
    ('"Fork conversation from here"',   '"从此处分叉对话"',                 1),
    ('"Rewind code to here"',           '"将代码回退到此处"',               1),
    ('"Fork conversation and rewind code"',
     '"分叉对话并回退代码"',             1),

    # ---- Fork / Rewind 对话框 ----
    ('"Fork and rewind"',               '"分叉并回退"',                     1),
    ('"Rewind code"',                   '"回退代码"',                       1),
    ('J?"Continue":"回退"',             'J?"继续":"回退"',                  1),
    ('"A new forked conversation will be created after rewinding."',
     '"回退后将创建一个新的分叉对话。"', 1),
    ('"The code "',                     '"代码 "',                          1),
    ('"has not changed"',               '"未变更"',                         1),
    ('", so no code will be restored."',
     '",因此不会还原任何代码。"',       1),
    ('"Rewinding does not affect files edited manually or via bash."',
     '"回退不会影响手动或通过 bash 编辑的文件。"', 1),
]


# ============================================================
# package.json - 仅替换 description / markdownDescription / enumDescriptions
# (setting key 自动派生的标题如 "Preferred Location" 不在 package.json 里, 不汉化)
# ============================================================
PACKAGE_TRANSLATIONS = [
    # ---- 环境变量子字段 ----
    ('"description": "Environment variable name"',
     '"description": "环境变量名"',     1),
    ('"description": "Environment variable value"',
     '"description": "环境变量值"',     1),

    # ---- 各 setting 的 description ----
    ('"description": "Environment variables to set when launching Claude.\\n\\nPrefer setting environment variables in Claude\'s settings.json.\\nSee documentation: https://code.claude.com/docs/en/settings"',
     '"description": "启动 Claude 时设置的环境变量。\\n\\n推荐在 Claude 的 settings.json 中设置环境变量。\\n参见文档:https://code.claude.com/docs/en/settings"', 1),

    ('"description": "Launch Claude in the terminal instead of the native UI."',
     '"description": "在终端中启动 Claude,而不是使用原生界面。"', 1),

    ('"description": "Allow bypass permissions mode. Recommended only for sandboxes with no internet access."',
     '"description": "允许使用跳过权限确认模式。仅推荐在无网络访问的沙箱中使用。"', 1),

    ('"description": "Executable path used to launch the Claude process."',
     '"description": "用于启动 Claude 进程的可执行文件路径。"', 1),

    ('"description": "Respect .gitignore files when performing file searches. Tip: You can still filter by other exclusion patterns in .ignore when this is disabled."',
     '"description": "执行文件搜索时遵循 .gitignore 文件。提示:禁用后仍可在 .ignore 中使用其他排除规则进行过滤。"', 1),

    ('"description": "Initial permission mode for new conversations."',
     '"description": "新对话的初始权限模式。"', 1),

    ('"description": "When true, never prompt for login/authentication in the extension. Used when authentication is handled externally."',
     '"description": "为 true 时,扩展永远不会提示登录/认证。用于外部处理认证的场景。"', 1),

    ('"description": "Automatically save files before Claude reads or writes them."',
     '"description": "Claude 读写文件前自动保存。"', 1),

    ('"description": "When enabled, use Ctrl/Cmd+Enter to send prompts instead of just Enter. This allows Enter to create new lines."',
     '"description": "启用后,使用 Ctrl/Cmd+Enter 发送消息,Enter 用于换行。"', 1),

    ('"description": "Where Claude opens by default. This setting updates automatically when you open Claude in a new location."',
     '"description": "Claude 默认打开的位置。在新位置打开 Claude 时此设置会自动更新。"', 1),

    ('"description": "Use the Cmd/Ctrl+N keyboard shortcut to start a new conversation when Claude is focused."',
     '"description": "Claude 处于焦点时,使用 Cmd/Ctrl+N 快捷键开启新对话。"', 1),

    ('"description": "Use Cmd/Ctrl+Shift+T to reopen the most recently closed Claude session tab. Only intercepts the shortcut when a Claude tab was the last thing closed; otherwise falls through to VS Code\'s normal reopen-closed-editor behavior."',
     '"description": "使用 Cmd/Ctrl+Shift+T 重新打开最近关闭的 Claude 会话标签。仅当最近关闭的是 Claude 标签时拦截此快捷键;否则按 VS Code 的默认行为处理。"', 1),

    ('"description": "Hide the onboarding checklist in Claude Code."',
     '"description": "隐藏 Claude Code 的新手引导清单。"', 1),

    ('"markdownDescription": "Automatically activate the workspace\'s Python environment when running Claude. Requires the [Python](https://marketplace.visualstudio.com/items?itemName=ms-python.python) extension."',
     '"markdownDescription": "运行 Claude 时自动激活工作区的 Python 环境。需要安装 [Python](https://marketplace.visualstudio.com/items?itemName=ms-python.python) 扩展。"', 1),

    # ---- enumDescriptions (preferredLocation 下拉选项) ----
    ('"Sidebar (Right)"',               '"侧边栏 (右侧)"',                  1),
    ('"Panel (New Tab)"',               '"面板 (新标签页)"',                1),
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


def targets(ext: Path) -> list[tuple[str, Path, Path, list]]:
    """返回所有需要处理的目标文件: (显示名, 文件, 备份, 翻译表)。"""
    return [
        ("webview/index.js", *webview_paths(ext), TRANSLATIONS),
        ("package.json",
         ext / "package.json",
         ext / "package.json.bak",
         PACKAGE_TRANSLATIONS),
    ]


# ============================================================
# 三个操作: apply / restore / status
# ============================================================
def _apply_one(name: str, target: Path, bak: Path, table: list) -> tuple[int, list]:
    """对单个文件应用翻译。返回 (已应用数, 跳过列表)。"""
    if not target.exists():
        print(f"[跳过] {name} 不存在")
        return 0, []

    if not bak.exists():
        shutil.copy2(target, bak)
        print(f"[备份] {name} -> {bak.name}")
    else:
        shutil.copy2(bak, target)

    data = target.read_text(encoding="utf-8")

    applied = 0
    skipped: list[tuple[str, int, int]] = []
    for needle, repl, expected in table:
        actual = data.count(needle)
        if actual == expected and expected > 0:
            data = data.replace(needle, repl)
            applied += 1
        else:
            skipped.append((needle, expected, actual))

    target.write_text(data, encoding="utf-8")
    return applied, skipped


def apply(ext: Path) -> int:
    print("[备份] 检测到已有备份,先从备份还原再汉化 (保证可重复执行)\n")

    total_applied = 0
    total_skipped: list[tuple[str, str, int, int]] = []
    for name, target, bak, table in targets(ext):
        applied, skipped = _apply_one(name, target, bak, table)
        print(f"  {name}: 应用 {applied} 处,跳过 {len(skipped)} 处")
        total_applied += applied
        for n, e, a in skipped:
            total_skipped.append((name, n, e, a))

    print(f"\n[完成] 共应用 {total_applied} 处,跳过 {len(total_skipped)} 处")
    if total_skipped:
        print("\n[跳过的字符串 - 可能是插件版本已变化]:")
        for name, n, e, a in total_skipped[:8]:
            preview = n if len(n) <= 60 else n[:57] + "..."
            print(f"  [{name}] expected={e} actual={a}  {preview}")
        if len(total_skipped) > 8:
            print(f"  ... 还有 {len(total_skipped) - 8} 条")
        print("\n(跳过的不会影响已应用的汉化,只是这几条对当前插件版本失效。)")

    print("\n下一步:")
    print("  - 仅 webview 改动: 在 VS Code 中 Ctrl+Shift+P -> 'Developer: Reload Window'")
    print("  - package.json 改动: 需完全退出 VS Code 再重新打开 (Reload Window 不够)")
    return 0


def restore(ext: Path) -> int:
    restored_any = False
    for name, target, bak, _ in targets(ext):
        if not bak.exists():
            print(f"[跳过] {name}: 没有备份")
            continue
        shutil.copy2(bak, target)
        print(f"[还原] {name} <- {bak.name}")
        restored_any = True

    if not restored_any:
        print("\n[错误] 没有找到任何备份文件,该插件可能从未被本工具汉化过。")
        return 1

    print("\n下一步: 完全退出 VS Code 再重新打开 (确保 package.json 的改动生效)")
    return 0


def status(ext: Path) -> int:
    print(f"插件目录: {ext}\n")

    sample_zh = "切换 Claude 焦点"
    for name, target, bak, _ in targets(ext):
        if not target.exists():
            print(f"  {name}: (不存在)")
            continue
        size = target.stat().st_size
        bak_info = f"已备份 ({bak.stat().st_size:,} 字节)" if bak.exists() else "未备份"
        print(f"  {name}: {size:,} 字节, {bak_info}")

    js, _ = webview_paths(ext)
    if js.exists():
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
