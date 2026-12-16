#!/usr/bin/env python3
"""上传 GitHub 前的本地敏感信息扫描（纯标准库，离线运行）。

用法（Windows / PowerShell，在脚本所在目录）:
    python scan_secrets.py            # 扫描当前目录
    python scan_secrets.py D:\\my-agent-scripts

只报告 文件:行号 + 类型，命中值一律打码，绝不完整打印。
退出码: 0 = 未发现高危项; 1 = 有高危项，先处理再上传。
注意: 这是启发式扫描，不能替代人工检查；聊天记录、好友信息等
内容层面的隐私它看不出来。
"""
import re
import sys
from pathlib import Path

# 高危：命中基本就是真密钥/令牌
HIGH = [
    ("OpenAI/通用 sk- 密钥", re.compile(r"sk-[A-Za-z0-9_\-]{20,}")),
    ("GitHub Token", re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}")),
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Google API Key", re.compile(r"AIza[0-9A-Za-z_\-]{35}")),
    ("私钥块", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("JWT", re.compile(r"eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")),
    ("Bearer Token", re.compile(r"(?i)bearer\s+[A-Za-z0-9_\-\.]{20,}")),
]
# 中危：变量名像密钥且赋了较长的值（排除明显的占位符）
ASSIGN = re.compile(
    r"(?i)(api[_-]?key|secret|token|password|passwd|cookie|auth)\s*[:=]\s*['\"]([^'\"]{8,})['\"]"
)
PLACEHOLDER = re.compile(r"(?i)your|example|placeholder|xxxx|123456|changeme|<.*>|\$\{|os\.environ|getenv")
# 低危提醒：本地绝对路径、邮箱
LOW = [
    ("本地绝对路径", re.compile(r"[A-Za-z]:\\Users\\[^\\\s'\"]+")),
    ("邮箱地址", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
]
RISKY_FILES = {".env", "cookies.json", "cookie.json", "session.json", "credentials.json", "id_rsa", "id_ed25519"}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"}
TEXT_EXT = {".py", ".js", ".ts", ".json", ".md", ".txt", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".ps1", ".bat", ".sh", ".html", ".css", ""}


def mask(value: str) -> str:
    return value[:4] + "***" if len(value) > 4 else "***"


def scan(root: Path) -> int:
    high = mid = low = 0
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_dir():
            continue
        rel = path.relative_to(root)
        if path.name in RISKY_FILES or path.suffix in {".pem", ".key"}:
            print(f"[高危] {rel}  <- 敏感文件本身，不要上传，加进 .gitignore")
            high += 1
            continue
        if path.suffix.lower() not in TEXT_EXT or path.stat().st_size > 2_000_000:
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        for i, line in enumerate(lines, 1):
            for label, pat in HIGH:
                m = pat.search(line)
                if m:
                    print(f"[高危] {rel}:{i}  {label}  ({mask(m.group(0))})")
                    high += 1
            m = ASSIGN.search(line)
            if m and not PLACEHOLDER.search(m.group(2)):
                print(f"[中危] {rel}:{i}  疑似硬编码 {m.group(1)}  ({mask(m.group(2))})，改读环境变量")
                mid += 1
            for label, pat in LOW:
                if pat.search(line):
                    print(f"[提醒] {rel}:{i}  {label}，确认是否要公开")
                    low += 1
    print(f"\n扫描完成: 高危 {high} / 中危 {mid} / 提醒 {low}")
    if high or mid:
        print("先处理上面高危/中危项（删掉、改环境变量，并轮换已暴露的密钥），再上传。")
        return 1
    print("未发现明显密钥。仍建议先建 Private 仓库，人工再看一遍再转 Public。")
    return 0


if __name__ == "__main__":
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    if not target.is_dir():
        print(f"目录不存在: {target}")
        raise SystemExit(2)
    raise SystemExit(scan(target))
