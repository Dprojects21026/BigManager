import json
import os
import shutil
from pathlib import Path
from .color_text import Color

class InfoNotEntered(Exception):
    pass

def printm(type_ , msg, *dirs, **kwargs):
    col = kwargs.get("col", "red")
    col1 = kwargs.get("col1", "yellow")
    col2 = kwargs.get("col2", "light red")

    if not isinstance(col, str) and not isinstance(col, tuple):
        raise TypeError("Color must be a str or tuple.")
    if not isinstance(col1, str) and not isinstance(col1, tuple):
        raise TypeError("Color_1 must be a str or tuple.")
    if not isinstance(col2, str) and not isinstance(col2, tuple):
        raise TypeError("Color_2 must be a str or tuple.")

    _dirs = dirs
    dirs = [type_]
    for _dir in _dirs:
        dirs.append(_dir)
    del _dirs
    pts = []
    for dir in dirs:
        pt1 = Color(
            text='[',
            rgb_sys=False,
            ready_color="red"
        )
        pt3 = Color(
            text=']',
            rgb_sys=False,
            ready_color="red"
        )
        if isinstance(col, str):
            pt1 = Color('[',False, ready_color=col)
        elif isinstance(col, tuple):
            pt1 = Color('[',True, rgb=col)

        if isinstance(dir, dict):
            col_ = dir.get("color")
            item = dir.get("item")
            pt2 = Color(
                text=str(item),
                rgb_sys=False,
                ready_color="green",
            )
            if isinstance(col1, str):
                pt2 = Color(
                    text=str(item),
                    rgb_sys=False,
                    ready_color=col1,
                )
            elif isinstance(col1, tuple):
                pt2 = Color(
                    text=str(item),
                    rgb_sys=True,
                    rgb=col1
                )
            if isinstance(col1, str):
                pt2 = Color(
                    text=str(item),
                    rgb_sys=False,
                    ready_color=col_
                )
            elif isinstance(col1, tuple):
                pt2 = Color(
                    text=str(item),
                    rgb_sys=True,
                    rgb=col_
                )
        else:
            pt2 = Color(
                text=str(dir),
                rgb_sys=False,
                ready_color="green",
            )
            if isinstance(col1, str):
                pt2 = Color(
                    text=str(dir),
                    rgb_sys=False,
                    ready_color=col1,
                )
            elif isinstance(col1, tuple):
                pt2 = Color(
                    text=str(dir),
                    rgb_sys=True,
                    rgb=col1
                )

        if isinstance(col, str):
            pt3 = Color(']', False, ready_color=col)
        elif isinstance(col, tuple):
            pt3 = Color(']', True, rgb=col)
        pt = pt1 + pt2 + pt3
        pts.append(pt)
    final_msg = ""
    for pt in pts:
        final_msg += str(pt)
    msg_ = Color(
        text=msg,
        rgb_sys=False,
        ready_color="red"
    )
    if isinstance(col2, str):
        msg_ = Color(
            text=msg,
            rgb_sys=False,
            ready_color=col2
        )
    elif isinstance(col2, tuple):
        msg_ = Color(
            text=msg,
            rgb_sys=True,
            rgb=col2
        )
    final_msg += " " + msg_
    print(final_msg)

def is_json(path: str | Path) -> bool:
    path = Path(path)
    try:
        with open(path, "r", encoding="utf-8") as f:
            _ = json.load(f)
        return True
    except (OSError, ValueError, TypeError):
        return False

def get_json_files(path: str | Path) -> list[Path]:
    path = Path(path)

    if not path.is_dir():
        raise NotADirectoryError(f"Directory does not exist: {path}")

    return [
        file for file in path.rglob("*")
        if file.is_file() and file.suffix.lower() == ".json"
    ]

def create_json_file(path: str | Path, parent_count: int = 0):
    path = Path(path)

    if not is_json(path):
        raise TypeError("Path must be a JSON file.")

    file_path = create_file(path, parent_count)

    if file_path.stat().st_size == 0:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump({}, f)

    return file_path

def create_file(path: str | Path, parent_count: int = 0):
    path = Path(path)
    if not isinstance(parent_count, int):
        raise TypeError("parent_count must be an integer.")
    if parent_count < 0:
        raise ValueError("parent_count cannot be negative.")

    file_path = Path(__file__).resolve()

    for _ in range(parent_count):
        file_path = file_path.parent

    file_path = file_path / path
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.touch(exist_ok=True)

    return file_path

def can_access_file(path: str | Path) -> bool:
    try:
        path = Path(path)

        if not path.is_file() or path.suffix.lower() != ".json":
            return False

        for parent in path.parents:
            if not os.access(parent, os.X_OK):
                return False

        return os.access(path, os.R_OK)

    except (OSError, ValueError, TypeError):
        return False

def is_folder_empty(path: str | Path) -> bool:
    path = Path(path)
    return path.is_dir() and not any(path.iterdir())

def clear_folder(path: str | Path) -> None:
    path = Path(path)

    if not path.is_dir():
        raise NotADirectoryError(f"Not a directory: {path}")

    for item in path.iterdir():
        if item.is_dir() and not item.is_symlink():
            shutil.rmtree(item)
        else:
            item.unlink()

def remove_file(path: str | Path) -> bool:
    path = Path(path)

    if path.is_file():
        path.unlink()
        return True

    return False

def create_folder(path: str | Path) -> bool:
    path = Path(path)

    if path.exists():
        return False

    path.mkdir(parents=True)
    return True

def remove_folder(path: str | Path) -> bool:
    path = Path(path)

    if path.is_dir():
        path.rmdir()
        return True
    return False
