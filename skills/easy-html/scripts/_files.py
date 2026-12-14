"""Local HTML file operations shared by the editing commands."""
import os
import secrets
import stat
from pathlib import Path


def read_text(path, *, errors="strict"):
    try:
        return Path(path).read_text(encoding="utf-8", errors=errors)
    except (OSError, UnicodeError) as exc:
        raise SystemExit(f"读取失败，请检查路径、权限和 UTF-8 编码：{path} ({exc})") from exc


def write_text(path, text):
    """Replace only after a complete write, preserving existing permissions."""
    temporary = None
    try:
        target = Path(path).resolve()
        mode = stat.S_IMODE(target.stat().st_mode) if target.exists() else None
        candidate = target.with_name(".easy-html-" + secrets.token_hex(12))
        with candidate.open("x", encoding="utf-8") as stream:
            temporary = candidate
            stream.write(text)
        if mode is not None:
            temporary.chmod(mode)
        os.replace(temporary, target)
        temporary = None
    except (OSError, UnicodeError) as exc:
        raise SystemExit(f"写入失败，请检查文件权限和可用空间：{path} ({exc})") from exc
    finally:
        if temporary is not None:
            try:
                temporary.unlink()
            except FileNotFoundError:
                pass
