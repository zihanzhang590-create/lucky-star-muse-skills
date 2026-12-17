# Concat Windows 安装避坑

实测（Concat 0.2.14，Windows）：

- 不要装到非系统盘的个人目录（如 D:\用户名\Concat）：非提权运行时写日志、automation.json、建工程全部报「拒绝访问 os error 5」。
- 按用户安装到 %LOCALAPPDATA%\Programs\Concat 完全正常，桌面 GUI 与窗口自动化服务（127.0.0.1:7420）可运行。
- 工程目录放 %USERPROFILE% 下（如 C:\Users\<user>\ConcatProjects），不要放 D 盘个人目录。
- MCP 两种模式：`concat.exe --mcp window` 操作 GUI 打开的工程（自动读 automation.json）；`--mcp headless` 直接操作磁盘工程，可写范围默认 %USERPROFILE%，可用 CONCAT_MCP_ROOTS 限定。
- 验证方法：concat_version + project_create 建一个 1920×1080/30fps 空工程冒烟。
- Concat 为 AGPL-3.0，个人使用无碍，二次分发代码需遵守 AGPL。

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.
