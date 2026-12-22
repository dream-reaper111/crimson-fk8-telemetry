#!/usr/bin/env bash
set -euo pipefail
systemctl --user disable --now crimson-fk8.service 2>/dev/null || true
systemctl --user disable --now crimson-fk8-recorder.service 2>/dev/null || true
systemctl --user disable --now crimson-fk8-kiosk.service 2>/dev/null || true
service_file="${HOME}/.config/systemd/user/crimson-fk8.service"
if [[ -f "$service_file" ]] && grep -q 'Description=Crimson FK8 local telemetry bridge' "$service_file"; then
  rm -- "$service_file"
fi
recorder_file="${HOME}/.config/systemd/user/crimson-fk8-recorder.service"
if [[ -f "$recorder_file" ]] && grep -q 'Description=Crimson FK8 persistent recorder' "$recorder_file"; then
  rm -- "$recorder_file"
fi
kiosk_file="${HOME}/.config/systemd/user/crimson-fk8-kiosk.service"
if [[ -f "$kiosk_file" ]] && grep -q 'Description=Crimson FK8 local fullscreen kiosk' "$kiosk_file"; then
  rm -- "$kiosk_file"
fi
systemctl --user daemon-reload
echo "Service removed. Project files, virtual environment, and recordings were retained."
