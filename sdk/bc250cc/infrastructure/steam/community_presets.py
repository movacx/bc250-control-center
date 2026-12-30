"""Community per-game presets: Proton MastaG upscaling/FG + BC-250 community fixes."""

from __future__ import annotations

import copy
import gzip
import io
import json
import os
import re
import tempfile
import unicodedata
import urllib.request
import zlib
from pathlib import Path

from bc250cc.shared.errors import ActionNeeded

from .preset_files import (
    commit_recoverable,
    drirc_change,
    locked_state,
    read_file,
    read_state,
    recover_files,
    state_bytes,
    state_path,
)
from .steam_launch_options import (
    _tokens,
    edit_game_launch_options,
    installed_compat_tools,
    installed_steam_game_folders,
    installed_steam_games,
    localconfig_files,
    read_all_compat_tools,
    read_all_launch_options,
    read_compat_tool,
    read_launch_options,
    set_compat_tool,
    set_launch_options,
    steam_config_files,
    steam_running,
)

MASTAG_URL = (
    "https://github.com/MastaG/linux-cachyos-bc250/releases/download/bc250-game-presets/game-presets.json.gz"
)
COMMUNITY_URL = "https://raw.githubusercontent.com/Necrosiak/bc250-toolkit-decky/main/games_db.json"
MAX_BYTES = 4 * 1024 * 1024
MODES = {"automatic": "", "matching": "matching", "everything": "everything", "off": "0"}
_OVERRIDE = re.compile(r"^BC250_GAME_PRESET=(?:matching|everything|0)(?:\s+|$)")
SCALERS = {
    "automatic": "Automatic", "0": "Disable OptiScaler", "freefg-all": "Keep overlay selection",
    "freefg-hlxfsr4": "HLX FSR 4", "freefg-hlxfsr4full": "HLX FSR 4 Full",
    "freefg": "FSR 4 RC12", "freefg-hlxdlss": "HLX DLSS Model E",
    "freefg-hlxdlssk": "HLX DLSS Preset K",
}
FRAME_GENERATION = {"automatic": "Automatic", "true": "On", "false": "Off"}
MASTAG_TOOLS = {"proton-cachyos-native-bc250", "proton-cachyos-slr-bc250", "protonge-latest-bc250"}
_SAFE_OPTION_KEY = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")

_MEM_CACHE: dict[str, tuple[tuple, dict]] = {}


def _cache(home: Path | None = None) -> Path:
    if home is not None:
        return Path(home) / ".cache"
    return Path(os.environ.get("XDG_CACHE_HOME") or (Path.home() / ".cache"))


def load_preset_state(home: Path | None = None) -> dict:
    try:
        return read_state(state_path(home))
    except (OSError, ValueError):
        return {"version": 1, "games": {}}


def _steam_profile(home: Path | None) -> Path:
    profiles = [path for path in localconfig_files(home) if path.parents[1].name.isdecimal()]
    if len(profiles) == 1:
        return profiles[0]
    recent = []
    for root in {path.parents[3] for path in profiles}:
        loginusers = root / "config/loginusers.vdf"
        if not loginusers.is_file():
            continue
        keys = []
        value = None
        for kind, _, _, token in _tokens(loginusers.read_text(encoding="utf-8")):
            if kind == "{":
                keys.append(value)
                value = None
            elif kind == "}":
                keys.pop()
            elif value is None:
                value = token
            else:
                if len(keys) == 2 and str(keys[1]).isdigit() and value.lower() == "mostrecent" and token == "1":
                    account = str(int(keys[1]) & 0xFFFFFFFF)
                    recent.extend(path for path in profiles if path.parents[3] == root and path.parents[1].name == account)
                value = None
    if len(recent) != 1:
        raise ActionNeeded("Could not identify one Steam account. Sign in to the intended account, then close Steam.")
    return recent[0]


def _active_steam_settings(home: Path | None) -> dict:
    try:
        profile = _steam_profile(home)
        launch = read_all_launch_options(profile.read_text(encoding="utf-8"))
        config = profile.parents[3] / "config/config.vdf"
        proton = read_all_compat_tools(config.read_text(encoding="utf-8")) if config.is_file() else {}
        return {appid: {"launch_options": launch.get(appid, ""), "compat_tool": proton.get(appid, "")}
                for appid in launch.keys() | proton.keys()}
    except (RuntimeError, OSError, ValueError):
        return {}


def _desktop_records(state: dict, home: Path | None) -> dict:
    try:
        return state.get("desktop_accounts", {}).get(str(_steam_profile(home)), {})
    except (RuntimeError, OSError, ValueError):
        return {}


def _data(blob: bytes, *, compressed: bool) -> dict:
    if len(blob) > MAX_BYTES:
        raise ValueError("The preset catalog is too large.")
    if compressed:
        with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
            blob = stream.read(MAX_BYTES + 1)
    if len(blob) > MAX_BYTES:
        raise ValueError("The preset catalog is too large.")
    data = json.loads(blob)
    if not isinstance(data, dict):
        raise ValueError("Invalid preset catalog.")
    if compressed and (data.get("schema") != 1 or not isinstance(data.get("games"), list)):
        raise ValueError("Unsupported MastaG preset catalog.")
    if not compressed and not isinstance(data.get("_meta"), dict):
        raise ValueError("Unsupported community catalog.")
    return data


def _read(path: Path, *, compressed: bool) -> dict:
    try:
        with path.open("rb") as stream:
            return _data(stream.read(MAX_BYTES + 1), compressed=compressed)
    except (OSError, ValueError, EOFError, zlib.error):
        return {}


def update_catalogs(home: Path | None = None) -> dict:
    """Download both catalogs atomically; keep previous cached copy on partial failure."""
    folder = _cache(home) / "bc250-control-center"
    folder.mkdir(parents=True, exist_ok=True)
    failures: list[str] = []
    for name, url, compressed in (
        ("mastag-game-presets.json.gz", MASTAG_URL, True),
        ("community-game-presets.json", COMMUNITY_URL, False),
    ):
        temporary: Path | None = None
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "BC250-Control-Center/2.0"})
            with urllib.request.urlopen(req, timeout=8) as response:
                blob = response.read(MAX_BYTES + 1)
            _data(blob, compressed=compressed)
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(blob)
            temporary.replace(folder / name)
        except (OSError, ValueError, EOFError, zlib.error):
            failures.append("MastaG" if compressed else "Necrosiak")
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    _MEM_CACHE.clear()
    return {**game_catalog(home), "refresh_failed": failures}


def _title(name: str) -> str:
    name = re.sub(r"[™®©'’\x60]", "", str(name or "").lower()).replace("&", " and ")
    name = "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^0-9a-z]+", " ", name).split())


def _applies_to_amd(when: object) -> bool:
    """Filter out settings/notes meant exclusively for NVIDIA or Intel GPUs."""
    if not isinstance(when, dict):
        return True
    gpu = str(when.get("gpu") or "").strip().lower()
    if not gpu:
        return True
    tokens = {part.strip() for part in gpu.split(",") if part.strip()}
    return not tokens or "amd" in tokens


def _extract_mastag_details(entry: dict) -> dict:
    compat = str(entry.get("compat") or "working").strip().lower()
    raw_proxy = entry.get("proxy")
    proxies = [
        str(p).strip()[:40]
        for p in (raw_proxy if isinstance(raw_proxy, list) else [])
        if isinstance(p, str) and p.strip()
    ][:6]

    fg_advice: list[dict[str, str]] = []
    notes_list = entry.get("notes")
    if isinstance(notes_list, list):
        for item in notes_list:
            if not isinstance(item, dict):
                continue
            fg = item.get("fg_advice")
            if isinstance(fg, dict) and _applies_to_amd(fg.get("when")):
                advice = str(fg.get("advice") or "").strip()
                fg_input = str(fg.get("input") or "").strip()
                when = fg.get("when") if isinstance(fg.get("when"), dict) else {}
                up_in = str(when.get("upscaler_input") or "").strip()
                if advice or fg_input:
                    fg_advice.append({
                        "advice": advice[:60],
                        "input": fg_input[:40],
                        "upscaler_input": up_in[:40],
                    })

    settings_rows: list[dict[str, str]] = []
    seen_settings: set[tuple[str, str, str]] = set()
    raw_settings = entry.get("settings")
    if isinstance(raw_settings, list):
        for item in raw_settings:
            if not isinstance(item, dict) or not isinstance(item.get("key"), str):
                continue
            when = item.get("when")
            if not _applies_to_amd(when):
                continue
            key = item["key"].strip()[:80]
            val = str(item.get("value") if item.get("value") is not None else "").strip()[:80]
            cond_parts = []
            if isinstance(when, dict):
                for wk in ("upscaler_input", "upscaler"):
                    if when.get(wk):
                        cond_parts.append(f"{wk}={when[wk]}")
            cond = ", ".join(cond_parts)[:80]
            sig = (key, val, cond)
            if key and sig not in seen_settings:
                seen_settings.add(sig)
                settings_rows.append({"key": key, "value": val, "when": cond})
            if len(settings_rows) >= 16:
                break

    pages = [
        str(url).strip()[:300]
        for url in (entry.get("pages") if isinstance(entry.get("pages"), list) else [])
        if isinstance(url, str) and url.startswith("https://")
    ][:3]

    return {
        "title": str(entry.get("title") or "")[:160],
        "compat": compat,
        "proxy": proxies,
        "fg_advice": fg_advice,
        "has_frame_gen": any(item.get("advice") == "works" for item in fg_advice),
        "settings_detail": settings_rows,
        "settings": [item["key"] for item in settings_rows],
        "pages": pages,
    }


def _sanitize_radv(radv: object) -> dict | None:
    if not isinstance(radv, dict):
        return None
    match = str(radv.get("match") or "").strip()
    opts = radv.get("options")
    if not match or len(match) > 160 or any(ord(c) < 32 for c in match) or not isinstance(opts, dict):
        return None
    cleaned_opts: dict[str, bool | int | str] = {}
    for k, v in opts.items():
        key = str(k).strip()
        if not _SAFE_OPTION_KEY.match(key):
            continue
        if isinstance(v, bool) or isinstance(v, int):
            cleaned_opts[key] = v
        elif isinstance(v, str) and len(v) <= 80 and not any(ord(c) < 32 for c in v):
            cleaned_opts[key] = v
    return {"match": match, "options": cleaned_opts} if cleaned_opts else None


def _normalize_variant(
    row: dict,
    *,
    index: int,
    base: dict | None = None,
    installed_protons: set[str] | None = None,
) -> dict:
    fields = (
        "label",
        "stability",
        "compat_tool",
        "proton",
        "proton_branch",
        "proton_note",
        "launch_options",
        "notes",
        "tested_on",
    )
    result: dict = {"index": index}
    for key in fields:
        val = row.get(key)
        if not isinstance(val, str) and base is not None and key in {"notes", "tested_on", "proton_note", "proton_branch"}:
            val = base.get(key)
        if isinstance(val, str) and val.strip():
            result[key] = val.strip()[:2000]
    if "label" not in result:
        result["label"] = "Recommended" if index == 0 else f"Option {index + 1}"
    req_src = row.get("requires") if isinstance(row.get("requires"), dict) else (base.get("requires") if base else None)
    if isinstance(req_src, dict):
        reqs = {
            key: value
            for key, value in req_src.items()
            if key in {"uma_min_mb", "gttsize", "note"} and type(value) in {str, int}
        }
        if reqs:
            result["requires"] = reqs
    radv = _sanitize_radv(row.get("radv"))
    if radv is not None:
        result["radv"] = radv
    tool = result.get("compat_tool") or ""
    if installed_protons is not None and tool:
        result["proton_installed"] = tool in installed_protons
    return result


def _extract_community_variants(other: dict, installed_protons: set[str] | None = None) -> list[dict]:
    variants = [_normalize_variant(other, index=0, installed_protons=installed_protons)]
    configs = other.get("configs")
    if isinstance(configs, list):
        for offset, cfg in enumerate(configs[:8], start=1):
            if isinstance(cfg, dict):
                variants.append(_normalize_variant(cfg, index=offset, base=other, installed_protons=installed_protons))
    return variants


def _load_cached_catalogs(home: Path | None = None) -> tuple[dict, dict]:
    cache = _cache(home)
    copies = (
        _read(cache / "bc250-fsr4/game-presets.json.gz", compressed=True),
        _read(cache / "bc250-control-center/mastag-game-presets.json.gz", compressed=True),
    )
    mastag = max(copies, key=lambda data: str(data.get("generated", "")))
    community = _read(cache / "bc250-control-center/community-game-presets.json", compressed=False)
    return mastag, community


def _index_mastag(mastag: dict) -> tuple[dict[str, dict], dict[str, dict], dict[str, dict]]:
    ids: dict[str, dict] = {}
    names: dict[str, dict] = {}
    exes: dict[str, dict] = {}
    for entry in mastag.get("games", []):
        if not isinstance(entry, dict) or not isinstance(entry.get("match"), dict):
            continue
        match = entry["match"]
        for index, key, transform in (
            (ids, "steam", lambda s: s.strip()),
            (names, "title", _title),
            (exes, "exe", lambda s: s.strip().lower()),
        ):
            values = match.get(key)
            if isinstance(values, list):
                for value in values:
                    if isinstance(value, str) and value.strip():
                        index.setdefault(transform(value), entry)
    return ids, names, exes


def _find_folder_exe_match(folder: Path | None, exes_index: dict[str, dict]) -> dict | None:
    if folder is None or not exes_index or not folder.is_dir():
        return None
    try:
        candidates = list(folder.glob("*.exe")) + list(folder.glob("*/*.exe")) + list(folder.glob("*/*/*.exe"))
    except OSError:
        return None
    for candidate in candidates[:80]:
        hit = exes_index.get(candidate.name.lower())
        if hit is not None:
            return hit
    return None


def current_preset_mode(options: str) -> str:
    match = _OVERRIDE.match(str(options or ""))
    if not match:
        return "automatic"
    token = match.group(0).strip().split("=", 1)[-1]
    for mode, value in MODES.items():
        if value == token:
            return mode
    return "automatic"


def _build_game_row(
    base: dict,
    entry: dict | None,
    other: object,
    *,
    steam_current: dict[str, str] | None = None,
    saved_state: dict | None = None,
    installed_protons: set[str] | None = None,
) -> dict:
    current_opts = (steam_current or {}).get("launch_options", "")
    current_tool = (steam_current or {}).get("compat_tool", "")
    mastag_mode = current_preset_mode(current_opts)
    saved = saved_state if isinstance(saved_state, dict) else {}

    row: dict = {
        "appid": str(base["appid"]),
        "name": str(base.get("name") or base["appid"]),
        "mastag": bool(entry),
        "graphics_supported": bool(entry or MASTAG_TOOLS.intersection(installed_protons or ())),
        "mastag_details": _extract_mastag_details(entry) if entry else None,
        "settings": [],
        "community": [],
        "current": {
            "launch_options": current_opts,
            "compat_tool": current_tool,
            "mastag_mode": mastag_mode,
            **graphics_options(current_opts),
            "radv": saved.get("radv"),
            "applied_variant": saved.get("applied_variant"),
            "has_backup": bool(saved.get("backup") or saved.get("radv")),
        },
    }
    if row["mastag_details"]:
        row["settings"] = row["mastag_details"]["settings"]
    if isinstance(other, dict):
        row["community"] = _extract_community_variants(other, installed_protons=installed_protons)
    return row


def lookup_game_presets(appid: str, name: str = "", *, home: Path | None = None) -> dict:
    """Return full MastaG + community preset metadata and live Steam state for one game."""
    mastag, community = _load_cached_catalogs(home)
    ids, names, exes = _index_mastag(mastag)
    appid_text = str(appid or "").strip()
    if not name and appid_text:
        for installed in installed_steam_games(home):
            if installed["appid"] == appid_text:
                name = installed["name"]
                break
    folders = {item["appid"]: item.get("path") for item in installed_steam_game_folders(home)}
    entry = (
        ids.get(appid_text)
        or (names.get(_title(name)) if name else None)
        or _find_folder_exe_match(folders.get(appid_text), exes)
    )
    other = community.get(appid_text)
    if not name and isinstance(other, dict) and isinstance(other.get("name"), str):
        name = other["name"]
    if not name and isinstance(entry, dict) and isinstance(entry.get("title"), str):
        name = entry["title"]
    steam_settings = _active_steam_settings(home)
    state = load_preset_state(home)
    records = _desktop_records(state, home)
    protons = installed_compat_tools(home)
    installed_id = any(game["appid"] == appid_text for game in installed_steam_games(home))
    if not entry and not isinstance(other, dict) and not records.get(appid_text) and not (
        installed_id and MASTAG_TOOLS.intersection(protons)
    ):
        return {
            "loaded": bool(mastag or community),
            "found": False,
            "appid": appid_text,
            "name": name,
            "mastag": False,
            "mastag_details": None,
            "settings": [],
            "community": [],
            "current": {
                "launch_options": steam_settings.get(appid_text, {}).get("launch_options", ""),
                "compat_tool": steam_settings.get(appid_text, {}).get("compat_tool", ""),
                "mastag_mode": current_preset_mode(steam_settings.get(appid_text, {}).get("launch_options", "")),
                "radv": (records.get(appid_text) or {}).get("radv"),
                "applied_variant": (records.get(appid_text) or {}).get("applied_variant"),
                "has_backup": bool((records.get(appid_text) or {}).get("backup")),
            },
        }
    row = _build_game_row(
        {"appid": appid_text, "name": name},
        entry,
        other,
        steam_current=steam_settings.get(appid_text),
        saved_state=records.get(appid_text),
        installed_protons=protons,
    )
    return {"loaded": bool(mastag or community), "found": True, **row}


def game_catalog(home: Path | None = None) -> dict:
    mastag, community = _load_cached_catalogs(home)
    ids, names, exes = _index_mastag(mastag)
    steam_settings = _active_steam_settings(home)
    state = load_preset_state(home)
    records = _desktop_records(state, home)
    protons = installed_compat_tools(home)
    folders = {item["appid"]: item.get("path") for item in installed_steam_game_folders(home)}

    matched = []
    for game in installed_steam_games(home):
        appid = game["appid"]
        entry = (
            ids.get(appid)
            or names.get(_title(game["name"]))
            or _find_folder_exe_match(folders.get(appid), exes)
        )
        other = community.get(appid)
        saved = records.get(appid)
        if not entry and not isinstance(other, dict) and not MASTAG_TOOLS.intersection(protons) and not (
            isinstance(saved, dict) and (saved.get("backup") or saved.get("radv"))
        ):
            continue
        matched.append(
            _build_game_row(
                game,
                entry,
                other,
                steam_current=steam_settings.get(appid),
                saved_state=saved,
                installed_protons=protons,
            )
        )
    mastag_total = len(mastag.get("games", [])) if isinstance(mastag.get("games"), list) else 0
    community_total = sum(1 for k, v in community.items() if not str(k).startswith("_") and isinstance(v, dict))
    meta = community.get("_meta") if isinstance(community.get("_meta"), dict) else {}
    return {
        "loaded": bool(mastag or community),
        "games": matched,
        "counts": {"mastag": mastag_total, "community": community_total},
        "generated": str(mastag.get("generated") or ""),
        "community_updated": str(meta.get("updated") or ""),
    }


def _file_sig(path: Path) -> tuple[int, int]:
    try:
        st = path.stat()
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return (0, 0)


def cached_game_catalog(home: Path | None = None) -> dict:
    """Fast mtime-memoized wrapper around :func:`game_catalog` for UI renders."""
    cache = _cache(home)
    watched = [
        cache / "bc250-fsr4/game-presets.json.gz",
        cache / "bc250-control-center/mastag-game-presets.json.gz",
        cache / "bc250-control-center/community-game-presets.json",
        state_path(home),
        *localconfig_files(home),
        *steam_config_files(home),
        *(profile.parents[3] / "config/loginusers.vdf" for profile in localconfig_files(home)),
    ]
    signature = tuple((str(p), *_file_sig(p)) for p in watched)
    cache_key = str(home or "")
    hit = _MEM_CACHE.get(cache_key)
    if hit is not None and hit[0] == signature:
        return hit[1]
    result = game_catalog(home)
    _MEM_CACHE[cache_key] = (signature, result)
    return result


# --------------------------------------------------------- Launch option edits

def preset_launch_options(options: str, mode: str) -> str:
    if mode not in MODES:
        raise ValueError("Unsupported MastaG preset mode.")
    body = _OVERRIDE.sub("", str(options or ""), count=1).strip()
    if re.search(r"\bBC250_GAME_PRESET\s*=", body):
        raise ActionNeeded(
            "This game already sets BC250_GAME_PRESET outside the leading option. Edit it in Steam first."
        )
    value = MODES[mode]
    if not value:
        return body
    command = body if "%command%" in body else "%command%" + (f" {body}" if body else "")
    return f"BC250_GAME_PRESET={value} {command}".strip()


def graphics_options(options: str) -> dict:
    result = {"scaler": "automatic", "frame_generation": "automatic"}
    for match in re.finditer(r'(?:^|\s)(PROTON_USE_OPTISCALER|BC250_OPTISCALER_EXTRA)=([^\s]+)', options.partition("%command%")[0]):
        key, value = match.groups()
        if key == "PROTON_USE_OPTISCALER" and value in SCALERS:
            result["scaler"] = value
        elif key == "BC250_OPTISCALER_EXTRA" and value in {"FrameGen.Enabled=true", "FrameGen.Enabled=false"}:
            result["frame_generation"] = value.rsplit("=", 1)[1]
    return result


def graphics_launch_options(options: str, scaler: str | None, frame_generation: str | None) -> str:
    if scaler not in (None, *SCALERS) or frame_generation not in (None, *FRAME_GENERATION):
        raise ValueError("Unsupported MastaG graphics setting.")
    if frame_generation == "true" and (scaler == "0" or (
        scaler is None and graphics_options(options)["scaler"] == "0"
    )):
        raise ValueError("FreeFG requires OptiScaler.")
    options = options.strip()
    mode = _OVERRIDE.match(options)
    prefix = mode.group(0).strip() if mode else ""
    body = options[mode.end():] if mode else options
    for key, value, allowed in (
        ("PROTON_USE_OPTISCALER", scaler, set(SCALERS) - {"automatic"}),
        ("BC250_OPTISCALER_EXTRA", None if frame_generation is None else
         f"FrameGen.Enabled={frame_generation}" if frame_generation != "automatic" else "automatic",
         {"FrameGen.Enabled=true", "FrameGen.Enabled=false"}),
    ):
        if value is None:
            continue
        head, marker, tail = body.partition("%command%")
        pattern = rf'(?<!\S){key}=([^\s]+)(?=\s|$)'
        matches = list(re.finditer(pattern, head))
        if len(matches) > 1 or any(match[1] not in allowed for match in matches):
            raise ActionNeeded("Edit the existing OptiScaler launch override in Steam first.")
        if not matches and re.search(rf"\b{key}\s*=", head):
            raise ActionNeeded("Edit the existing OptiScaler launch override in Steam first.")
        if value == "automatic" and not matches:
            continue
        head = re.sub(pattern, "", head).lstrip()
        if marker:
            body = head + marker + tail
        else:
            body = "%command%" + (f" {head.strip()}" if head.strip() else "")
        if value != "automatic":
            body = f"{key}={value} {body}"
    return " ".join(part for part in (prefix, body.strip()) if part)


def merge_community_launch_options(existing: str, community_options: str) -> str:
    """Apply a community launch-option string while preserving any leading BC250_GAME_PRESET."""
    cleaned = str(community_options or "").strip()
    if not cleaned or len(cleaned) > 2000 or any(ord(c) < 32 for c in cleaned):
        raise ValueError("Invalid community launch options.")
    leading_match = _OVERRIDE.match(str(existing or ""))
    leading = leading_match.group(0).strip() if leading_match else ""
    if leading and not _OVERRIDE.match(cleaned) and not re.search(r"\bBC250_GAME_PRESET\s*=", cleaned):
        if "%command%" not in cleaned:
            cleaned = f"{cleaned} %command%"
        return f"{leading} {cleaned}"
    return cleaned


def _require_closed_steam(proc: Path) -> None:
    if steam_running(proc):
        raise ActionNeeded("Close Steam completely first (Steam > Exit), then try again.")


def _steam_change(path, appid, backup, field, transform, reader, writer, *, restore=False):
    before = read_file(path)
    if before is None:
        raise ActionNeeded(f"Steam settings file is missing: {path.name}")
    text = before.decode("utf-8")
    value = reader(text, appid)
    record = backup.get(field)
    if record and value != record["applied"]:
        raise ActionNeeded(f"{path.name} was changed in Steam after this preset was applied.")
    target = record["original"] if restore else transform(value)
    if value == target:
        return (path, before, before)
    updated = writer(text, appid, target)
    if reader(updated, appid) != target:
        raise RuntimeError(f"Steam did not accept the new value in {path.name}.")
    if not restore:
        backup[field] = {"original": record["original"] if record else value, "applied": target}
    return (path, before, updated.encode("utf-8"))


def _recover_desktop(path, home, proc):
    drirc = (Path(home or Path.home()) / ".drirc").resolve()
    profiles = localconfig_files(home)
    allowed = {path, drirc, *profiles, *(profile.parents[3] / "config/config.vdf" for profile in profiles)}
    return recover_files(path, allowed, check=lambda _path: _require_closed_steam(proc))


def _save_transaction(path, before_state, state, home, changes, proc):
    changes.append(drirc_change(home, before_state, state))
    changes.append((path, read_file(path), state_bytes(state)))
    commit_recoverable(path, changes, check=lambda _path: _require_closed_steam(proc))
    _MEM_CACHE.clear()


def apply_game_preset_plan(
    appid: str,
    *,
    mastag_mode: str | None = None,
    scaler: str | None = None,
    frame_generation: str | None = None,
    variant_index: int | None = None,
    apply_launch: bool = True,
    apply_proton: bool = True,
    apply_radv: bool = True,
    home: Path | None = None,
    proc: Path = Path("/proc"),
) -> dict:
    """Apply the plan to the last active account, rolling back any completed writes on error."""
    appid = str(appid or "").strip()
    if not re.fullmatch(r"[0-9]+", appid):
        raise ValueError("Invalid Steam app id.")
    _require_closed_steam(proc)
    info = lookup_game_presets(appid, home=home)
    if not info.get("found"):
        raise ActionNeeded("No community preset was found for this Steam game.")
    if mastag_mode not in (None, *MODES):
        raise ValueError("Unsupported MastaG preset mode.")
    if mastag_mode not in (None, "automatic") and not info.get("mastag"):
        raise ActionNeeded("No MastaG preset was found for this Steam game.")
    if (scaler is not None or frame_generation is not None) and not info.get("graphics_supported"):
        raise ActionNeeded("Install a MastaG Proton build before configuring OptiScaler.")
    variants = info.get("community") or []
    if variant_index is not None and not 0 <= variant_index < len(variants):
        raise ValueError("Unsupported community preset variant.")
    variant = variants[variant_index] if variant_index is not None else {}
    profile = _steam_profile(home)
    config = profile.parents[3] / "config/config.vdf"
    path = state_path(home)

    with locked_state(path) as original:
        if _recover_desktop(path, home, proc):
            original = read_state(path)
        state = copy.deepcopy(original)
        accounts = state.setdefault("desktop_accounts", {})
        games = accounts.setdefault(str(profile), {})
        record = games.setdefault(appid, {})
        backup = record.setdefault("backup", {})
        changes = []
        launch = variant.get("launch_options") if apply_launch else None
        proton = variant.get("compat_tool") if apply_proton else None
        account = profile.parents[1].name
        if (state.get("decky_accounts", {}).get(account, {}).get(appid)
                or state.get("decky_pending", {}).get(account, {}).get(appid)):
            raise ActionNeeded("Restore the existing preset in Decky first.")
        if mastag_mode is not None or launch or scaler is not None or frame_generation is not None:
            def compose(existing):
                options = merge_community_launch_options(existing, launch) if launch else existing
                if mastag_mode is not None:
                    options = preset_launch_options(options, mastag_mode)
                previous = graphics_options(existing) if launch else {}
                chosen_scaler = scaler
                chosen_fg = frame_generation
                if launch and chosen_scaler is None and previous.get("scaler") not in (None, "automatic"):
                    chosen_scaler = previous["scaler"]
                if launch and chosen_fg is None and previous.get("frame_generation") not in (None, "automatic"):
                    chosen_fg = previous["frame_generation"]
                if chosen_scaler is not None or chosen_fg is not None:
                    options = graphics_launch_options(options, chosen_scaler, chosen_fg)
                return options

            changes.append(_steam_change(profile, appid, backup, "launch", compose, read_launch_options, set_launch_options))
        if proton:
            for group in ("decky_accounts", "decky_pending"):
                for entries in state.get(group, {}).values():
                    other = entries.get(appid) or {}
                    if "compat_tool" in other.get("backup", {}) or "compat_tool" in other.get("after", {}):
                        raise ActionNeeded("Restore the existing Proton preset in Decky first.")
            # Steam stores the forced Proton mapping per installation, outside userdata.
            for other_profile, other_games in accounts.items():
                if other_profile != str(profile) and Path(other_profile).parents[3] == profile.parents[3]:
                    if (other_games.get(appid, {}).get("backup") or {}).get("proton"):
                        raise ActionNeeded("Restore this game's Proton preset in the Steam account that applied it first.")
            if not re.fullmatch(r"[A-Za-z0-9_. +-]{1,128}", proton):
                raise ValueError("Invalid Proton compatibility tool name.")
            changes.append(_steam_change(config, appid, backup, "proton", lambda _: proton, read_compat_tool, set_compat_tool))
        changed_radv = False
        if variant and apply_radv:
            rule = _sanitize_radv(variant.get("radv"))
            changed_radv = record.get("radv") != rule
            if rule:
                record["radv"] = rule
            else:
                record.pop("radv", None)
        changed_launch = any(p == profile and before != after for p, before, after in changes)
        changed_proton = any(p == config and before != after for p, before, after in changes)
        if changed_launch or changed_proton or changed_radv:
            if variant:
                record["applied_variant"] = variant.get("label")
            if not backup:
                record.pop("backup", None)
            _save_transaction(path, original, state, home, changes, proc)
    return {
        "appid": appid, "changed": changed_launch or changed_proton or changed_radv,
        "changed_launch": changed_launch, "changed_proton": changed_proton, "changed_radv": changed_radv,
    }


def restore_game_preset(appid: str, *, home: Path | None = None, proc: Path = Path("/proc")) -> dict:
    appid = str(appid or "").strip()
    if not re.fullmatch(r"[0-9]+", appid):
        raise ValueError("Invalid Steam app id.")
    _require_closed_steam(proc)
    profile = _steam_profile(home)
    path = state_path(home)
    with locked_state(path) as original:
        if _recover_desktop(path, home, proc):
            original = read_state(path)
        state = copy.deepcopy(original)
        games = state.get("desktop_accounts", {}).get(str(profile), {})
        record = games.pop(appid, None)
        if record is None:
            raise ActionNeeded("No preset backup was found for this Steam account.")
        backup = record.get("backup") or {}
        changes = []
        config = profile.parents[3] / "config/config.vdf"
        if "launch" in backup:
            changes.append(_steam_change(profile, appid, backup, "launch", None, read_launch_options, set_launch_options, restore=True))
        if "proton" in backup:
            changes.append(_steam_change(config, appid, backup, "proton", None, read_compat_tool, set_compat_tool, restore=True))
        _save_transaction(path, original, state, home, changes, proc)
    return {"appid": appid, "restored": True, "changed": True}


def apply_preset(appid: str, mode: str, *, home: Path | None = None) -> dict:
    if not any(game["appid"] == appid and game["mastag"] for game in game_catalog(home)["games"]):
        raise ActionNeeded("No MastaG preset was found for this installed Steam game.")
    return edit_game_launch_options(appid, lambda options: preset_launch_options(options, mode), home=home)


def apply_community_launch_options(appid: str, launch_options: str, *, home: Path | None = None) -> dict:
    """Save community-recommended launch options for an installed Steam game."""
    return edit_game_launch_options(
        appid,
        lambda options: merge_community_launch_options(options, launch_options),
        home=home,
    )
