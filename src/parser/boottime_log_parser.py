"""Parser for BootTime log file.

Extracts entries into dictionaries with fields:
- Timestamp: ISO string
- Log_type: 'BootTime'
- Component: 'BootUpTime'
- Boot_to_webpa_ready_uptime: Uptime value in seconds
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterator, Optional

ISO_START_RE = re.compile(r"^(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})\s+\[BootUpTime\]\s+boot_to_WEBPA_READY_uptime=(?P<uptime>\d+)$")

# Regular expressions for detecting log levels (same pattern used elsewhere)
LOG_LEVEL_PATTERNS = {
    'error': re.compile(r'error|fail|exception|critical', re.IGNORECASE),
    'warn': re.compile(r'warn(?:ing)?', re.IGNORECASE),
    'notice': re.compile(r'notice', re.IGNORECASE),
    'info': re.compile(r'info|success|complete', re.IGNORECASE)
}


class BootTimeLogParser:
    """Parser for the BootTime log file.
    
    Converts BootTime log format to structured JSON with fields:
    - Timestamp: ISO string from log entry
    - Log_type: Always 'BootTime'
    - Component: Always 'BootUpTime'
    - Boot_to_webpa_ready_uptime: Time in seconds
    - Level: Log severity level. BootTime logs do not include severity keywords, so this will be 'INFO'
    """

    LOG_TYPE = "BootTime"
    COMPONENT = "BootUpTime"

    def _detect_log_level(self, message: str) -> str:
        """Detect log level from message content using LOG_LEVEL_PATTERNS.

        Returns the level as uppercase (ERROR/WARN/NOTICE/INFO). Defaults to 'INFO'.
        """
        for level, pattern in LOG_LEVEL_PATTERNS.items():
            if pattern.search(message):
                return level.upper()
        return 'INFO'

    def parse_line(self, line: str) -> Optional[Dict[str, str]]:
        """Parse a single line and return a dict with the required fields.

        Returns None for blank or unparseable lines.
        """
        text = line.rstrip("\n")
        if not text.strip():
            return None

        m = ISO_START_RE.match(text)
        if m:
            ts_raw = m.group("ts")
            uptime = m.group("uptime")
            try:
                # Validate/normalize timestamp
                dt = datetime.fromisoformat(ts_raw)
                ts = dt.isoformat()
            except Exception:
                ts = ts_raw

            # Determine log level using patterns; default to INFO if none match
            level = self._detect_log_level(text)

            return {
                "Timestamp": ts,
                "Log_type": self.LOG_TYPE,
                "Component": self.COMPONENT,
                "Boot_to_webpa_ready_uptime": uptime,
                "Level": level
            }

        return None

    def parse_file(self, path: str) -> Iterator[Dict[str, str]]:
        """Yield parsed entries for the given file path."""
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                entry = self.parse_line(line)
                if entry:
                    yield entry

    def write_json(self, src_path: str, dst_path: str) -> None:
        """Parse the source file and write JSON array to destination path.
        
        Args:
            src_path: Path to the BootTime log source file
            dst_path: Path where JSON output should be written
        """
        entries = list(self.parse_file(src_path))
        
        # Write entries to JSON
        with open(dst_path, "w", encoding="utf-8") as out:
            json.dump(entries, out, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    import os
    import sys

    # Get project root directory (2 levels up from this script)
    script_dir = Path(__file__).parent
    project_root = script_dir.parent.parent
    
    # Setup paths
    data_dir = project_root / "data"
    json_dir = project_root / "json_data"
    
    # Get JSON filename from parser filename (without _parser.py)
    json_name = Path(__file__).stem.replace('_parser', '') + '.json'
    
    # Find the BootTime log file in data directory
    boot_files = list(data_dir.glob("*BootTime*.log"))
    if not boot_files:
        print("Error: No BootTime log files found in data directory")
        sys.exit(1)
    
    # Use the most recent file if multiple exist
    src = str(sorted(boot_files)[-1])
    
    # Setup output path
    os.makedirs(json_dir, exist_ok=True)
    dst = str(json_dir / json_name)
    
    # Parse and write JSON
    p = BootTimeLogParser()
    p.write_json(src, dst)
    print(f"Parsed {Path(src).name}")
    print(f"Wrote JSON to {dst}")
