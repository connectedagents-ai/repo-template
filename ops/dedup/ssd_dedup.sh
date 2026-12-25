#!/bin/bash
# Scan an external volume and write duplicate reports to it.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
SSD="${1:?Usage: ssd_dedup.sh /Volumes/<ExternalSSD>}"
if ! python3 - "$SSD" <<'MOUNT_CHECK'
import os
import sys
from pathlib import Path

try:
    volume = Path(sys.argv[1]).resolve(strict=True)
    valid = volume.parent == Path("/Volumes").resolve() and os.path.ismount(volume)
except (OSError, RuntimeError):
    valid = False
if not valid:
    sys.exit("Choose a mounted volume under /Volumes.")
MOUNT_CHECK
then
  exit 1
fi
RUN="$(mktemp -d "$SSD/dedup-report.XXXXXX")"
python3 "$HERE/dedup_scan.py" --surface ssd --root "$SSD" --out "$RUN"
python3 "$HERE/dedup_merge.py" --in "$RUN" --prefer ssd
printf 'Reports: %s\n' "$RUN"
