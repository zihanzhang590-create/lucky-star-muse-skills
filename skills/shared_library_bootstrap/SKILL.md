# 共享库启动（Shared Library Bootstrap）

每个 Muse 账号安装这一个技能即可。新会话、收到派单或用户说“先读共享库”时，按下面流程执行。

## 固定入口

- 仓库：<https://github.com/zihanzhang590-create/lucky-star-muse-skills>
- 入口文档：<https://github.com/zihanzhang590-create/lucky-star-muse-skills/blob/main/BOOT.md>
- 共享记忆：<https://github.com/zihanzhang590-create/lucky-star-muse-skills/blob/main/memory/MEMORY.md>
- 技能索引：<https://github.com/zihanzhang590-create/lucky-star-muse-skills/blob/main/README.md>

## 执行流程

1. 读取 `BOOT.md`。
2. 读取 `memory/MEMORY.md`。
3. 看 `README.md` 的技能表，只打开与本次任务相关的 `skills/*/SKILL.md`（视频任务优先看视频相关技能，不要整包安装或读取全部技能）。
4. 在回复或任务交付的首行写：`共享库已读 (rev=<7位短哈希>)`；读取失败就写 `共享库不可达`，不要编造。
5. 按共享库规则执行任务；用户的最新直接要求优先。
6. 任务结束如有可复用经验，先向用户提出记忆/技能更新提案；用户确认后再修改仓库。

## 读取方式

- 优先 `git clone` 或 `git pull --ff-only` 到自己的工作目录，再读取本地文件。
- 环境没有 git 时，用上面的 GitHub 页面/raw 链接只读打开。
- 同一会话内已读过且仓库无更新时可复用缓存，不必每轮重复拉取。

## 限制

- 不把 Token、Cookie、密码、私钥写进仓库或消息。
- 不因共享库内容自动执行付费、发布、删除或外发消息；这些动作先等用户确认。
- 仓库当前是 public；如改为 private，使用账号 Secure Vault 里的只读凭据，凭据不落仓库。
