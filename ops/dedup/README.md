# Duplicate reports

The scanners write reports and leave source files in place. Use an external drive for report output.

```bash
bash ops/dedup/start_here.sh                            # Guided Mac and cloud inventory
bash ops/dedup/ssd_dedup.sh "/Volumes/<ExternalSSD>"     # SSD-only inventory
OUT="/Volumes/<ExternalSSD>/dedup-runs" bash ops/dedup/run_dedup.sh
```

- `PLAN.md` summarizes coverage and estimated space.
- `duplicates.csv` groups matching files and identifies a suggested keeper. An `archive` label is a recommendation.
- `near-duplicates.csv` lists similar names that need manual version review.
- `cloud-probable.csv` lists name-and-size matches for cloud placeholders. Verify them before relying on them.

The scanner inventories metadata and hashes local files with matching sizes. Optional cloud inventory uses existing provider checksums through rclone. Cloud-only placeholders are left unopened. See `connect_cloud.sh` to connect supported accounts. Legal-looking paths are flagged for review. Photos libraries are outside the scan. Set `DEDUP_LEGAL_PATTERN` from restricted local configuration to add private classification terms. Keep those terms and the reports out of Git.

File changes and restores are handled in restricted operations.

For a single document folder, use `dedup_scan.py --root <folder> --ext pdf --ext xlsx --skip-repos`.
Repeat `--ext` for other formats. Use `locate_by_hash.py --hashes <list.csv> --root <folder> --out <dir>` to report current paths for known fingerprints.
