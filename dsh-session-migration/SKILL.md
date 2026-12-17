# DSH 联络会话超限迁移

实测教训：云端 agent 与本地 DeepSeek Harness 的联络会话会随附件增长，请求体约 8.6MB 超过 8MiB 上限后每轮直接失败，且无 /compact 可用。预防与迁移方法：

## 预防

- 大文件交付优先传压缩版并注明，原始大文件走链接或本地路径。
- 定期新建联络会话，不要无限堆附件。
- 把长期记忆写进 DSH 全局自动加载的 AGENTS.md（所有会话启动读取），记忆不依赖单个会话。

## 迁移步骤

1. 云端调用 `session/create` 新建会话，更新本地 session.json 记录（保留旧会话 ID 备注）。
2. 向新会话发迁移通知：旧会话停用原因、分工、待办、关键安装状态。
3. 让新会话把新 ID 转告 DSH 主会话，后续派单走新会话。
4. 旧会话不删除，留作历史检索。

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.
