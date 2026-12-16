"""Flowseal 2.0.0 profile loading. Only the settings helpers run under cmd."""

from pathlib import Path
import os
import re
import subprocess

FOLDER_NAME = "zapret-discord-youtube-2.0.0"


def profiles(root):
    return sorted(
        p.name
        for p in Path(root).glob("*.bat")
        if p.is_file() and p.name.lower() != "service.bat"
    )


def settings(root):
    # The upstream helper also creates missing user lists.
    command = (
        "chcp 65001 >nul & call service.bat load_user_lists & "
        "call service.bat load_game_filter & call service.bat load_youtube_ws & "
        "set GameFilter & set YoutubeWS"
    )
    result = subprocess.run(
        command,
        cwd=root,
        shell=True,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=12,
        creationflags=subprocess.CREATE_NO_WINDOW,
        encoding="utf-8",
        errors="replace",
        check=True,
        env={
            k: v
            for k, v in os.environ.items()
            if not k.lower().startswith(("gamefilter", "youtubews"))
        },
    )
    values = {}
    for line in result.stdout.splitlines():
        key, _, value = line.partition("=")
        values[key.lower()] = value
    if not all(
        values.get(k) for k in ("gamefiltertcp", "gamefilterudp", "youtubewsmode")
    ):
        raise ValueError("Flowseal settings unavailable")
    values.setdefault("youtubewsoptions", "")
    values.setdefault("youtubewsprofile", "")
    return values


def command_line(root, name, values):
    root = Path(root).resolve()
    if name not in profiles(root):
        raise ValueError("Unknown profile")
    source = (root / name).read_text(encoding="utf-8-sig")
    match = re.search(r'(?im)^start\s+.*?"%BIN%winws2\.exe"\s+', source)
    if not match:
        raise ValueError("Missing winws2 command")
    args = " ".join(
        line.rstrip(" ^")
        for line in source[match.end() :].splitlines()
        if line.strip() and not line.startswith(("::", "rem "))
    )
    paths = {key: str(root / key) + os.sep for key in ("bin", "lists", "lua")}
    variables = {**values, **paths}
    args = re.sub(r"%(\w+)%", lambda m: variables[m[1].lower()], args)
    if "^" in args or re.search(r"%\w+%", args):
        raise ValueError("Incomplete profile")
    return f'"{root / "bin" / "winws2.exe"}" {args}'


def launch(root, name):
    command = command_line(root, name, settings(root))
    process = subprocess.Popen(
        command, cwd=Path(root) / "bin", creationflags=subprocess.CREATE_NO_WINDOW
    )
    try:
        code = process.wait(timeout=0.45)
    except subprocess.TimeoutExpired:
        return process
    raise RuntimeError(f"winws2 exited during startup ({code})")
