"""Parser for ArmConsolelog — empty-file-creation requested but includes parsing utility.

Extracts entries into dictionaries with fields:
- Timestamp: ISO string
- Log_type: 'ArmConsolelog'
- Log_text: the remaining message text
- Component: 'ArmConsole'
- Level: Log level (INFO, ERROR, WARN, NOTICE)

This parser is intentionally small and focused on the provided file format.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Dict, Iterator, Optional


ISO_START_RE = re.compile(r"^(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})\s*(?:[:\-])\s*(?P<msg>.*)$")

# Regular expressions for detecting log levels
LOG_LEVEL_PATTERNS = {
    'error': re.compile(r'error|fail|exception|critical', re.IGNORECASE),
    'warn': re.compile(r'warn(?:ing)?', re.IGNORECASE),
    'notice': re.compile(r'notice', re.IGNORECASE),
    'info': re.compile(r'info|success|complete', re.IGNORECASE)
}


class ArmConsolelogParser:
    """Parser for the ArmConsolelog file.
    
    Converts ArmConsolelog format to structured JSON with fields:
    - Timestamp: ISO string from log entry
    - Log_type: Always 'ArmConsolelog'
    - Log_text: The actual message text
    - Component: Always 'ArmConsole'
    - Level: Detected log level (INFO, ERROR, WARN, NOTICE)
    """

    LOG_TYPE = "ArmConsolelog"
    COMPONENT = "ArmConsole"

    def _detect_log_level(self, message: str) -> str:
        """Detect log level from message content.
        
        Args:
            message: The log message text
            
        Returns:
            str: Detected log level (info, error, warn, notice) or 'INFO' as default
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
            msg = m.group("msg").strip()
            # Normalize timestamp (keep as ISO string)
            try:
                # Validate/normalize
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

        # Fallback: if no leading timestamp, attempt to find an ISO timestamp anywhere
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
            }

        # Could not parse
        return {
            "Timestamp": "",
            "Log_type": self.LOG_TYPE,
            "Log_text": text,
            "Component": self.COMPONENT,
        }

    def parse_file(self, path: str) -> Iterator[Dict[str, str]]:
        """Yield parsed entries for the given file path."""
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                entry = self.parse_line(line)
                if entry:
                    yield entry

    def write_json(self, src_path: str, dst_path: str) -> None:
        """Parse the source file and write JSON array to destination path.
        
        Removes duplicate entries based on Log_text, keeping only the latest entry
        based on Timestamp for each unique message.
        
        Args:
            src_path: Path to the ArmConsolelog source file
            dst_path: Path where JSON output should be written
        """
        entries = list(self.parse_file(src_path))
        
        # Create a dictionary to store the latest entry for each unique Log_text
        unique_entries = {}
        for entry in entries:
            log_text = entry["Log_text"]
            
            # If this is a new message or has a more recent timestamp, update it
            if (log_text not in unique_entries or 
                entry["Timestamp"] > unique_entries[log_text]["Timestamp"]):
                unique_entries[log_text] = entry
        
        # Convert back to list and sort by timestamp
        deduplicated_entries = list(unique_entries.values())
        deduplicated_entries.sort(key=lambda x: x["Timestamp"], reverse=True)
        
        # Write the deduplicated entries to JSON
        with open(dst_path, "w", encoding="utf-8") as out:
            json.dump(deduplicated_entries, out, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    import os
    import sys
    from pathlib import Path

    # Get project root directory (2 levels up from this script)
    script_dir = Path(__file__).parent
    project_root = script_dir.parent.parent
    
    # Setup paths
    data_dir = project_root / "data"
    json_dir = project_root / "json_data"
    
    # Get JSON filename from parser filename (without _parser.py)
    json_name = Path(__file__).stem.replace('_parser', '') + '.json'
    
    # Find the ArmConsolelog file in data directory
    armconsole_files = list(data_dir.glob("*ArmConsolelog*.txt*"))
    if not armconsole_files:
        print("Error: No ArmConsolelog files found in data directory")
        sys.exit(1)
    
    # Use the most recent file if multiple exist
    src = str(sorted(armconsole_files)[-1])
    
    # Setup output path
    os.makedirs(json_dir, exist_ok=True)
    dst = str(json_dir / json_name)
    
    # Parse and write JSON
    p = ArmConsolelogParser()
    p.write_json(src, dst)
    print(f"Parsed {Path(src).name}")
    print(f"Wrote JSON to {dst}")
