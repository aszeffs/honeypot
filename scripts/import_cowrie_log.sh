#!/bin/bash
set -euo pipefail

SOURCE_LOG="/opt/cowrie/source/var/log/cowrie/cowrie.json"
INCOMING="/opt/dashboard/incoming"
DATABASE="/opt/dashboard/data/lab.sqlite3"

systemctl stop cowrie.service
restart_cowrie=1
restart_sensor() {
  if [[ "$restart_cowrie" == "1" ]]; then
    systemctl start cowrie.service
  fi
}
trap restart_sensor EXIT

if [[ -s "$SOURCE_LOG" ]]; then
  batch="$INCOMING/cowrie-$(date -u +%Y%m%dT%H%M%SZ)-$$.jsonl"
  mv "$SOURCE_LOG" "$batch"
  chown dashboard:dashboard "$batch"
fi

systemctl start cowrie.service
restart_cowrie=0

sudo -u dashboard /opt/dashboard/venv/bin/python -m honeypot_dashboard.collector \
  --input-dir "$INCOMING" \
  --database "$DATABASE"
