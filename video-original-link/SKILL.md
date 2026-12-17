# 视频原片链接交付

用户要求（2026-12-17）：之后生成的视频，一律用原片生成浏览器可公开访问的链接交付，不要只给压缩版。

## 流程

1. 视频生成完成后，定位原片文件（生成工具返回的 local_path，不要用压缩/放大版替代）。
2. 上传原片到 Muse 内置文件存储：
   ```bash
   /opt/hatch/bin/remote-storage upload-file --path <原片路径>
   ```
3. 把返回的 url 发给用户，注明文件大小、链接到期时间（expires_at），并提醒拿到链接的人都能访问。
4. 同时在聊天里附上视频本身方便预览；原片过大打不开时，再额外给压缩版，但链接必须是原片的。

## 注意

- 上传大文件可能耗时数分钟，耐心等，不要重复上传同一文件。
- 链接会过期，用户需要时重新上传生成新链接。
- 涉及隐私内容的视频，上传前先经用户确认。

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.
