# Lucky Star Muse Skills ⭐

四个我自己在用的中文 Muse 技能，外加一个上传 GitHub 前的密钥扫描小工具。

不整包安装几百个第三方技能，只留小而专、自己能看懂每一行的。

## 所有 Muse 先读（多账号共享库）

每个新的 Muse 账号、每个新会话/新任务开始前，先按顺序读取：

1. [`BOOT.md`](BOOT.md) — 共享库启动协议
2. [`memory/MEMORY.md`](memory/MEMORY.md) — 所有账号共用的长期记忆
3. 本 README 的技能索引 → 只打开与当前任务相关的 `skills/*/SKILL.md`

每个账号只需加载一个 [`shared_library_bootstrap`](skills/shared_library_bootstrap/SKILL.md) 启动技能；其余记忆和技能以本仓库为准，避免各账号各存一份导致版本漂移。读完在回复首行写 `共享库已读 (rev=<短哈希>)`；读不到就写 `共享库不可达`。

DSH 侧的 `muse-hub` 会自动在每次派单/新账号启动时附带“共享库必读”前缀；如果账号没有技能自动加载机制，这个前缀就是触发入口。

## 技能

| 技能 | 用途 |
|---|---|
| [shared_library_bootstrap](skills/shared_library_bootstrap/SKILL.md) | 共享库启动：新会话先读 BOOT.md、共享记忆和任务相关技能，所有 Muse 共用同一套资料 |
| [ai_content_side_hustle](skills/ai_content_side_hustle/SKILL.md) | AI 内容副业流水线：市场调研 → 选题打分 → 抖音/小红书/公众号三版稿 → 发布确认 → 数据复盘，零成本优先 |
| [github_skill_scout_safe](skills/github_skill_scout_safe/SKILL.md) | GitHub 技能安全挖掘：找新技能先核实真实性、许可证和安全风险，报告后确认才装，永不碰 Cookie |
| [weekly_learn_review](skills/weekly_learn_review/SKILL.md) | 每周复盘沉淀：复盘任务并提出记忆/技能更新建议，确认后才写入，不自动拉取或安装 |
| [muse-dsh-bridge](muse-dsh-bridge/SKILL.md) | Muse × DeepSeek Harness 双 Agent 桥接：经 Tailscale 把云端 Muse 与本地 DSH 连起来分工协作，云端管内容与研究，本地管文件与软件运行 |

## 工具

### scan_secrets.py

上传 GitHub 前扫一遍有没有把密钥带上。纯 Python 标准库，离线运行，只报文件和行号，命中值打码。

```powershell
python tools/scan_secrets.py 你的脚本目录
```

会检查 sk- 密钥、GitHub Token、Google/AWS Key、私钥、JWT、.env/cookie 等敏感文件和硬编码的 password/token。

注意：它看不出聊天记录、好友信息这类内容隐私。建议先建 Private 仓库，人工看一遍再转 Public。

## 安装技能

把 `skills/` 下的技能文件夹复制到 Muse 的 custom skills 目录即可；`muse-dsh-bridge/` 在仓库根目录，同样把整个文件夹复制过去（包含 `bin/` 下的桥接脚本），再按它的 SKILL.md 做一次性配置。

## License

MIT
