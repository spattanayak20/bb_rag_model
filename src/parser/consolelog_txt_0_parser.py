"""Parser for Consolelog files.

Extracts entries into dictionaries with fields:
- Timestamp: ISO string
- Log_type: 'Consolelog'
- Log_text: the remaining message text
- Component: 'Console'
- Level: Detected log level (ERROR, WARN, NOTICE, INFO)

Behavior:
- Auto-finds the most recent Consolelog file in `data/` when run with no args
- Writes JSON to `json_data/<parser_file_stem>.json`
- Deduplicates messages by `Log_text`, keeping the latest by Timestamp
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterator, Optional

ISO_START_RE = re.compile(r"^(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})\s*(?:[:\-])?\s*(?P<msg>.*)$")

# Regular expressions for detecting log levels
LOG_LEVEL_PATTERNS = {
    'error': re.compile(r'error|fail|exception|critical', re.IGNORECASE),
    'warn': re.compile(r'warn(?:ing)?', re.IGNORECASE),
    'notice': re.compile(r'notice', re.IGNORECASE),
    'info': re.compile(r'info|success|complete', re.IGNORECASE)
}


class ConsolelogParser:
    """Parser for Consolelog files"""

    LOG_TYPE = "Consolelog"
    COMPONENT = "Console"

    def _detect_log_level(self, message: str) -> str:
        for level, pattern in LOG_LEVEL_PATTERNS.items():
            if pattern.search(message):
                return level.upper()
        return 'INFO'

    def parse_line(self, line: str) -> Optional[Dict[str, str]]:
        text = line.rstrip("\n")
        if not text.strip():
            return None

        m = ISO_START_RE.match(text)
        if m:
            ts_raw = m.group("ts")
            msg = m.group("msg").strip()
            try:
                dt = datetime.fromisoformat(ts_raw)
                ts = dt.isoformat()
            except Exception:
                ts = ts_raw

            return {
                "Timestamp": ts,
                "Log_type": self.LOG_TYPE,
                "Log_text": msg,
                "Component": self.COMPONENT,
                "Level": self._detect_log_level(msg)
            }

        # fallback: try to find iso timestamp anywhere and treat remainder as message
        iso_any = re.search(r"(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})", text)
        if iso_any:
            ts_raw = iso_any.group("ts")
            msg = text[iso_any.end():].lstrip(" :-")
            try:
                ts = datetime.fromisoformat(ts_raw).isoformat()
            except Exception:
                ts = ts_raw
            return {
                "Timestamp": ts,
                "Log_type": self.LOG_TYPE,
                "Log_text": msg.strip(),
                "Component": self.COMPONENT,
                "Level": self._detect_log_level(msg)
            }

        # Could not parse timestamp; return raw text with empty timestamp
        return {
            "Timestamp": "",
            "Log_type": self.LOG_TYPE,
            "Log_text": text,
            "Component": self.COMPONENT,
            "Level": self._detect_log_level(text)
        }

    def parse_file(self, path: str) -> Iterator[Dict[str, str]]:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                entry = self.parse_line(line)
                if entry:
                    yield entry

    def write_json(self, src_path: str, dst_path: str) -> None:
        entries = list(self.parse_file(src_path))

        # deduplicate by Log_text, keep latest by Timestamp
        unique = {}
        for e in entries:
            key = e.get("Log_text", "")
            if not key:
                # if empty message, include by unique id (timestamp)
                key = f"__empty__::{e.get('Timestamp','')}"
            if key not in unique or e.get("Timestamp", "") > unique[key].get("Timestamp", ""):
                unique[key] = e

        out_list = list(unique.values())
        out_list.sort(key=lambda x: x.get("Timestamp", ""), reverse=True)

        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
        with open(dst_path, "w", encoding="utf-8") as fh:
            json.dump(out_list, fh, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # Auto-discover the most recent Consolelog file and write JSON named after this parser
    script_dir = Path(__file__).parent
    project_root = script_dir.parent.parent
    data_dir = project_root / "data"
    json_dir = project_root / "json_data"

    parser_stem = Path(__file__).stem.replace('_parser', '')
    json_name = parser_stem + ".json"

    candidates = list(data_dir.glob("*Consolelog*.txt*"))
    if not candidates:
        print(f"Error: No Consolelog files found in {data_dir}")
        raise SystemExit(1)

    src = str(sorted(candidates)[-1])
    os.makedirs(json_dir, exist_ok=True)
    dst = str(json_dir / json_name)

    p = ConsolelogParser()
    p.write_json(src, dst)
    print(f"Parsed {Path(src).name}")
    print(f"Wrote JSON to {dst}")
