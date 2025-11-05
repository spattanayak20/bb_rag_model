import random
import json
import os

def random_mac():
    return ":".join(["%02X" % random.randint(0,255) for _ in range(6)])

def random_sno(i):
    return f"SN{100000+i}"

def random_firmware():
    return f"004.011.{random.randint(1,120):03d}"

info_texts = [
    "The device with the firmware version {firmware} has successfully updated the IPv4 system time.",
    "NTP quick sync succeeded, set ntp status as 3.",
    "Device NTP sync completed successfully.",
    "System time synced via NTP.",
    "NTP sync succeeded, set ntp status as 3."
]

error_texts = [
    "The device with the firmware version {firmware} hasn't successfully updated the IPv4 system time.",
    "NTP quick sync failed, set ntp status as 0.",
    "Device failed to sync NTP time.",
    "Unable to reach NTP server, sync failed.",
    "NTP sync not successful, retry scheduled.",
    "NTP sync failed, system time not updated."
]

logs = []

for i in range(1, 101):
    mac = random_mac()
    sno = random_sno(i)
    fw = random_firmware()
    ts = f"2025-09-{random.randint(10,30):02d}T{random.randint(0,23):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}"

    level = random.choice(["INFO", "ERROR"])
    if level == "INFO":
        template = random.choice(info_texts)
        text = template.format(firmware=fw)
    else:
        template = random.choice(error_texts)
        text = template.format(firmware=fw)
    logs.append({
        "MAC": mac,
        "Serial_Number": sno,
        "Firmware_Version": fw,
        "Timestamp": ts,
        "Log_type": "ntp_log",
        "Log_text": text,
        "Component": "NTP",
        "Level": level
    })

with open(os.path.join(os.getcwd(), "ntp_device_logs.json"), "w") as f:
    json.dump(logs, f, indent=2)