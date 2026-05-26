# Claude Code 插件汉化

把 VS Code / Cursor 的 **Claude Code** 扩展界面汉化成简体中文。

## 这是什么

Claude Code（Anthropic 官方插件）默认只有英文界面。这个工具用脚本替换插件内的 UI 字符串，把常见的几十处英文标签译成中文。所有改动都在你本地，不联网、不发送任何数据。

汉化范围：

- 命令菜单 (`/` 弹出的列表) —— 筛选操作 / 切换模型 / 强度 / 思考 …
- 模式选择器 —— 编辑前询问 / 自动编辑 / 计划模式 …
- 登录页 —— Claude.ai 订阅 / Anthropic 控制台 / Bedrock、Foundry 或 Vertex …
- 会话历史侧边栏 —— 搜索会话 / 未命名 …
- 账户与用量面板 —— 账户 / 用量 / 邮箱 / 套餐 …
- 输入框 placeholder
- 空对话页面的轮播提示

**不会汉化的部分**：模型名（"Auto" / "Sonnet 4.6" / "Opus 4.7 (1M context)" 等）、模型描述句、"Pro Plan"、"Sign out"、"Manage subscription"、相对时间（"5m ago"）—— 这些来自 Claude 的 CLI 二进制 (`claude.exe` / `claude`)，改起来需要二进制级修改，风险高，本工具不动它。

## 系统要求

- 已在 VS Code / VS Code Insiders / Cursor / Windsurf 之一安装了 Claude Code 扩展
- Python 3.8+（Windows 用户去 https://python.org 下载安装，**安装时勾选 "Add Python to PATH"**）

## 使用

### Windows 用户

1. 双击 **`汉化-Windows.bat`**
2. 在菜单里选 `1` 应用汉化
3. **回到 VS Code，按 `Ctrl+Shift+P`，运行 "Developer: Reload Window"**

### macOS / Linux 用户

```bash
chmod +x 汉化-Mac-Linux.sh
./汉化-Mac-Linux.sh
```

或直接：

```bash
python3 cc_zh_cn.py
```

### 命令行用法（高级）

```bash
python cc_zh_cn.py          # 交互式菜单
python cc_zh_cn.py apply    # 直接应用汉化
python cc_zh_cn.py restore  # 还原英文
python cc_zh_cn.py status   # 查看当前状态
```

## 还原英文

随时可以还原 —— 脚本第一次运行时会把原版 `index.js` 备份为 `index.js.bak`。

- 双击启动器 → 选 `2`，或
- 命令行：`python cc_zh_cn.py restore`

然后在 VS Code 里 Reload Window。

## 常见问题

**Q: 插件升级后中文没了？**
A: 每次插件升级，旧目录会被整体替换，备份和翻译都会消失。重新运行一次汉化脚本即可。脚本会自动定位新版本的路径。

**Q: 提示 "未找到 Claude Code 插件"？**
A: 请先在 VS Code / Cursor 中安装 Claude Code 扩展（市场搜索 "Claude Code"）。

**Q: 应用后界面没有变？**
A: 必须 **Reload Window**。`Ctrl+Shift+P` → 输入 `Developer: Reload Window` 回车。如果还不行，完全退出 VS Code（包括托盘图标）再重开。

**Q: 提示某些字符串"已跳过"？**
A: 说明你的插件版本对应的字符串发生了变化（比如新版改了文案）。已应用的部分仍然生效，只是这几条对当前版本失效。提个 issue 给原作者即可。

**Q: 安全吗？会偷我的代码 / API key 吗？**
A: 脚本是单文件纯 Python，没有任何网络请求，只对 `webview/index.js` 这一个文件做文本替换。可以打开 `cc_zh_cn.py` 自己看，全部逻辑在 200 行内。

**Q: 改坏了，VS Code 打不开 Claude Code 面板？**
A: 运行 `python cc_zh_cn.py restore`，或手动用 `webview/index.js.bak` 覆盖 `webview/index.js`。如果连备份都丢了，去 VS Code 扩展市场重新安装一次 Claude Code 扩展即可。

## 卸载

直接还原英文版（脚本 → `2`）。`index.js.bak` 备份文件可以保留也可以删 —— 没用了。

## 工作原理

Claude Code 扩展的聊天面板是一个跑在 VS Code Webview 里的 React 应用，所有的静态 UI 字符串都打包在 `<扩展目录>/webview/index.js` 这个 4.8MB 的 minified 文件里，**字符串以明文形式存在**。本工具做的事情就是用 Python 把指定的英文字符串一对一替换成中文，仅此而已。

每个替换都会先校验"预期出现次数 == 实际出现次数"，不匹配则跳过该条（不影响其它条），所以遇到新版本时也不会破坏插件。

## 许可

MIT。随便改，随便发，自负风险。
