from __future__ import annotations

"""Script to create empty parser files for log data files.

This script scans the data directory for log files and creates corresponding empty parser files
if they don't already exist.
"""
import os
import re
from datetime import datetime
from typing import Dict, Iterator, Optional

# Template for empty parser files
PARSER_TEMPLATE = ''  # Empty template - files will be created empty

def sanitize_name(name: str, timestamp: str) -> str:
    """Convert a log filename into a valid parser filename.

    This no longer prefixes the parser name with the year. It converts the
    original filename (the part after the timestamp) into a normalized
    snake_case-ish name that is safe for filenames and matches the project's
    parser naming convention.

    Examples:
      'ArmConsolelog.txt.0' -> 'armconsolelog_txt_0'
      'Consolelog.txt.1'   -> 'consolelog_txt_1'
    """
    # Work on the part after the timestamp; remove any leading/trailing whitespace
    s = name.strip().lower()

    # Replace dots with underscores first (common in our data filenames)
    s = s.replace('.', '_')

    # Replace any sequence of non-alphanumeric characters with a single underscore
    s = re.sub(r"[^a-z0-9]+", "_", s)

    # Remove any leading/trailing underscores
    s = s.strip("_")

    return s

def create_parser_files(data_dir: str, parser_dir: str) -> None:
    """Create empty parser files for all log files in the data directory."""
    # Ensure parser directory exists
    os.makedirs(parser_dir, exist_ok=True)
    
    # Track statistics
    created = []
    skipped = []
    empty_files = []
    
    # Process each file in data directory
    for entry in os.scandir(data_dir):
        if not entry.is_file():
            continue
            
        # Check if file has timestamp pattern
        match = re.match(r'(\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2})_(.*)', entry.name)
        if not match:
            continue
            
        timestamp, rest_of_name = match.groups()
        
        # Check if file has content
        if os.path.getsize(entry.path) == 0:
            empty_files.append(entry.name)
            continue
            
        # Generate sanitized name for the parser
        parser_name = sanitize_name(rest_of_name, timestamp)
        
        # Generate parser file path
        parser_file = os.path.join(parser_dir, f"{parser_name}_parser.py")
        
        # Skip if parser already exists
        if os.path.exists(parser_file):
            skipped.append(parser_name)
            continue
        
        # Create empty parser file
        with open(parser_file, 'w') as f:
            f.write(PARSER_TEMPLATE)  # Creates an empty file
        created.append(parser_name)
    
    # Print summary
    print(f"\nParser Creation Summary:")
    print(f"------------------------")
    print(f"Created {len(created)} new parsers:")
    for name in sorted(created):
        print(f"  - {name}_parser.py")
    print(f"\nSkipped {len(skipped)} existing parsers:")
    for name in sorted(skipped):
        print(f"  - {name}_parser.py")
    if empty_files:
        print(f"\nSkipped {len(empty_files)} empty files:")
        for name in sorted(empty_files):
            print(f"  - {name}")


if __name__ == '__main__':
    # Define paths relative to script location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.dirname(script_dir)  # Parent directory of script directory
    data_dir = os.path.join(base_dir, 'data')
    parser_dir = os.path.join(script_dir, 'parser')
    
    # Create parser files
    create_parser_files(data_dir, parser_dir)