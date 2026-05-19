"""
Machine-local configuration helpers for the pyaedt-hfss-antenna skill.

The repository stores config.example.yaml. Each machine stores its real paths in
local.config.yaml, which is intentionally ignored by Git.
"""

from __future__ import annotations

import argparse
import copy
import os
import platform
import sys
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve().parents[1]
LOCAL_CONFIG = SKILL_ROOT / "local.config.yaml"
EXAMPLE_CONFIG = SKILL_ROOT / "config.example.yaml"

DEFAULT_CONFIG: dict[str, dict[str, Any]] = {
    "system": {
        "os": platform.system(),
        "release": platform.release(),
        "path_style": "windows" if os.name == "nt" else "posix",
    },
    "aedt": {
        "exe": "",
        "version": "",
        "ansysem_root": "",
    },
    "python": {
        "exe": sys.executable,
    },
    "runtime": {
        "default_non_graphical": True,
        "default_cores": 8,
        "new_desktop": True,
    },
}


def parse_scalar(value: str) -> Any:
    value = value.strip()
    if value.startswith(("'", '"')) and value.endswith(("'", '"')):
        return value[1:-1]
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    try:
        return int(value)
    except ValueError:
        return value


def dump_scalar(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    text = str(value).replace("\\", "/").replace('"', '\\"')
    return f'"{text}"'


def load_config(path: Path = LOCAL_CONFIG) -> dict[str, dict[str, Any]]:
    config = copy.deepcopy(DEFAULT_CONFIG)
    if not path.exists():
        return config

    current_section: str | None = None
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not raw_line.startswith((" ", "\t")) and line.endswith(":"):
            current_section = line[:-1].strip()
            config.setdefault(current_section, {})
            continue
        if current_section and ":" in line:
            key, value = line.split(":", 1)
            config[current_section][key.strip()] = parse_scalar(value)
    return config


def save_config(config: dict[str, dict[str, Any]], path: Path = LOCAL_CONFIG) -> None:
    lines: list[str] = [
        "# Machine-local configuration for pyaedt-hfss-antenna.",
        "# This file is ignored by Git because paths differ between machines.",
        "",
    ]
    for section in ("system", "aedt", "python", "runtime"):
        lines.append(f"{section}:")
        for key, value in config.get(section, {}).items():
            lines.append(f"  {key}: {dump_scalar(value)}")
        lines.append("")
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def version_from_code(code: str) -> str:
    if len(code) == 3 and code.isdigit():
        return f"20{code[:2]}.{code[2]}"
    return ""


def detect_aedt_candidates() -> list[tuple[str, Path]]:
    candidates: list[tuple[str, Path]] = []
    for key, value in os.environ.items():
        if key.startswith("ANSYSEM_ROOT") and value:
            root = Path(value)
            exe = root / "ansysedt.exe"
            if exe.exists():
                candidates.append((version_from_code(key.replace("ANSYSEM_ROOT", "")), exe))

    if os.name == "nt":
        bases = [
            Path(r"C:\Program Files\AnsysEM"),
            Path(r"C:\Program Files\AnsysEM\AnsysEM"),
            Path(r"D:\ANSYS Inc"),
            Path(r"C:\ANSYS Inc"),
        ]
        for base in bases:
            if not base.exists():
                continue
            for child in base.glob("v*"):
                code = child.name.lower().lstrip("v")
                possible = [
                    child / "AnsysEM" / "ansysedt.exe",
                    child / "Win64" / "ansysedt.exe",
                    child / "AnsysEM" / "Win64" / "ansysedt.exe",
                ]
                for exe in possible:
                    if exe.exists():
                        item = (version_from_code(code), exe)
                        if item not in candidates:
                            candidates.append(item)

    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates


def apply_detected_defaults(config: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    updated = copy.deepcopy(config)
    updated.setdefault("system", {})
    updated["system"]["os"] = platform.system()
    updated["system"]["release"] = platform.release()
    updated["system"]["path_style"] = "windows" if os.name == "nt" else "posix"
    if not updated["python"].get("exe"):
        updated["python"]["exe"] = sys.executable

    aedt_raw = str(updated["aedt"].get("exe") or "").strip()
    aedt_exe = Path(aedt_raw) if aedt_raw else None
    if aedt_exe is None or not aedt_exe.exists():
        detected = detect_aedt_candidates()
        if detected:
            version, exe = detected[0]
            updated["aedt"]["exe"] = str(exe)
            updated["aedt"]["version"] = updated["aedt"].get("version") or version
            updated["aedt"]["ansysem_root"] = str(exe.parent)
    return updated


def validate_config(config: dict[str, dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    configured_os = str(config.get("system", {}).get("os") or "").strip()
    current_os = platform.system()
    if configured_os and configured_os != current_os:
        errors.append(f"Config was created for {configured_os}, current OS is {current_os}")
    aedt_raw = str(config.get("aedt", {}).get("exe") or "").strip()
    python_raw = str(config.get("python", {}).get("exe") or "").strip()
    if not aedt_raw:
        errors.append("AEDT exe path is empty")
    elif not Path(aedt_raw).exists():
        errors.append(f"AEDT exe not found: {aedt_raw}")
    if not python_raw:
        errors.append("Python exe path is empty")
    elif not Path(python_raw).exists():
        errors.append(f"Python exe not found: {python_raw}")
    if not str(config.get("aedt", {}).get("version") or "").strip():
        errors.append("AEDT version is empty, for example 2026.1")
    return errors


def prompt_path(label: str, current: str, must_exist: bool = True) -> str:
    while True:
        suffix = f" [{current}]" if current else ""
        try:
            value = input(f"{label}{suffix}: ").strip().strip('"')
        except EOFError as exc:
            raise RuntimeError("interactive input is not available; run this command in a terminal") from exc
        if not value and current:
            value = current
        if not must_exist or Path(value).exists():
            return value
        print(f"  Path does not exist: {value}")


def init_or_repair_config(path: Path = LOCAL_CONFIG, interactive: bool = True) -> dict[str, dict[str, Any]]:
    config = apply_detected_defaults(load_config(path))
    errors = validate_config(config)
    if errors and interactive:
        print("\nMachine-local config needs attention:")
        for error in errors:
            print(f"  - {error}")
        print("\nPress Enter to accept detected/default values, or type the correct path/value.")
        config["aedt"]["exe"] = prompt_path("AEDT ansysedt.exe path", str(config["aedt"].get("exe") or ""))
        config["aedt"]["ansysem_root"] = str(Path(str(config["aedt"]["exe"])).parent)
        version = input(f"AEDT version, e.g. 2026.1 [{config['aedt'].get('version') or ''}]: ").strip()
        if version:
            config["aedt"]["version"] = version
        config["python"]["exe"] = prompt_path("Python executable path", str(config["python"].get("exe") or sys.executable))
    elif errors:
        details = "\n".join(f"  - {error}" for error in errors)
        raise RuntimeError(
            "local config is incomplete and interactive input is not available.\n"
            f"{details}\n"
            "Run this command in a terminal: python scripts/check_env.py --init"
        )

    save_config(config, path)
    return config


def print_config(config: dict[str, dict[str, Any]]) -> None:
    for section, values in config.items():
        print(f"{section}:")
        for key, value in values.items():
            print(f"  {key}: {value}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage pyaedt-hfss-antenna local.config.yaml")
    parser.add_argument("--init", action="store_true", help="create or repair local.config.yaml interactively")
    parser.add_argument("--validate", action="store_true", help="validate local.config.yaml")
    parser.add_argument("--show", action="store_true", help="print the effective local config")
    args = parser.parse_args()

    if args.init:
        config = init_or_repair_config(interactive=True)
        print(f"\n[ok] wrote {LOCAL_CONFIG}")
        print_config(config)
        return 0

    config = apply_detected_defaults(load_config())
    if args.show:
        print_config(config)

    if args.validate:
        errors = validate_config(config)
        if errors:
            for error in errors:
                print(f"[err] {error}")
            print(f"\nRun: {sys.executable} {Path(__file__).name} --init")
            return 1
        print("[ok] local config is valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
