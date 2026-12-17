# Muse × DeepSeek Harness 双 Agent 桥接

把云端 Muse 和本地 DeepSeek Harness (DSH) 连起来分工协作：Muse 管云端内容、研究、生图生视频；DSH 管本地文件、登录态、本地软件运行与剪辑导出。

## 架构

```
Muse (云端) --Tailscale--> 本地电脑 DSH (127.0.0.1:3080)
                    tailscale serve 转发 + operator cookie 认证
```

## 一次性配置

1. 本地电脑和 Muse 都加入同一个 Tailscale 网络。
2. 本地运行 `tailscale serve --bg http://127.0.0.1:3080`（需先在 Tailscale 管理后台启用 Serve）。
3. DSH 启动参数加 `--trusted-host <你的MagicDNS名> --public-url https://<你的MagicDNS名>`，否则 /api 返回 403。
4. 把 DSH 启动时打印的 launch token 存入 Muse Secure Vault（custom connector，query_param:token），不要发到聊天里。令牌每次重启轮换，但换到的 operator cookie 约 30 天有效且重启不失效，桥接脚本会缓存它。

## 使用

```bash
export DSH_HOST=your-pc.your-tailnet.ts.net
python3 bin/dsh.py check   # 验证连接
python3 bin/dsh.py send    # 从 stdin 读消息发到联络会话并等回复
```

## 协议要点

- 认证：`GET /connect?token=<launchToken>&interactions=none` 换 operator cookie，后续请求带 cookie，不用 Authorization 头。
- RPC：`POST /api/<method>`，JSON 信封 `{"type":"client-request","rpcId":"...","method":"...","payload":{"args":{...}}}`。
- 会话：`session/create`、`session/prompt`（queue 模式）、`session/wait`、`session/state`；最终回复取 `assistant/message` 事件的 text 块。
- 文件交付：`POST /api/session/uploadFileBinary?sessionId=<id>&name=<file>` 原始字节上传，再用 file content block 发 receiptId。
- 联络会话上下文会随附件增长，接近上限时新建会话迁移，并把分工记忆写进 DSH 本地持久文件。

## 安全红线

- 令牌、Cookie、密钥只进 Secure Vault 或本地缓存文件（chmod 600），永不写进聊天、仓库或回报。
- 付费、对外发布、账号操作先经用户确认。
- 不自动轮询派单，用户说一声再检查。

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.
