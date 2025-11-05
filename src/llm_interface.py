import json
import re
from pathlib import Path

# --------- LOG PARSING ---------
def parse_logs(json_path):
    logs = []
    with open(json_path, "r") as f:
        entries = json.load(f)
    for entry in entries:
        meta = f"{entry['Timestamp']} NTP [{entry['Level']}] MAC {entry['MAC']} SN {entry['Serial_Number']} FW {entry['Firmware_Version']}"
        chunk = {
            "content": f"{meta}: {entry['Log_text']}",
            "source": "log",
            "mac": entry['MAC'],
            "serial": entry['Serial_Number'],
            "level": entry['Level'],
            "timestamp": entry['Timestamp']
        }
        logs.append(chunk)
    return logs

# --------- DOC PARSING (MD) ---------
def parse_markdown(md_path):
    doc_chunks = []
    with open(md_path, "r") as file:
        lines = file.readlines()
    
    chunk = []
    section = None
    for line in lines:
        # Section heading
        if line.strip().startswith('##'):
            if chunk:
                doc_chunks.append({
                    "content": ''.join(chunk).strip(),
                    "source": "doc",
                    "section": section
                })
                chunk = []
            section = line.strip().strip('#').strip()
        elif line.strip():  # Add non-empty line
            chunk.append(line)
    if chunk:  # Add the last chunk
        doc_chunks.append({
            "content": ''.join(chunk).strip(),
            "source": "doc",
            "section": section
        })
    return doc_chunks

# --------- COMBINE PARSED CHUNKS ---------
def build_final_chunks(log_json, doc_md):
    logs = parse_logs(log_json)
    docs = parse_markdown(doc_md)
    return logs + docs

# --------- USAGE -----------
if __name__ == "__main__":
    # Change these paths if your structure differs
    log_json = Path("ntp_device_logs.json")
    doc_md = Path("docs/ntp_log_reference.md")

    all_chunks = build_final_chunks(log_json, doc_md)

    # Example: Print a sample
    for i, chunk in enumerate(all_chunks[:5]):
        print(f"\n---Chunk #{i+1}---\nSource: {chunk['source']}\nContent:\n{chunk['content'][:400]}...\n")
    
    # (Optionally) Save for next pipeline step:
    with open("all_chunks.json", "w") as f:
        json.dump(all_chunks, f, indent=2)
