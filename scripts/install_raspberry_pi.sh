#!/usr/bin/env bash
set -euo pipefail
root_dir="$(cd "$(dirname "$0")/.." && pwd)"
obd_port=""
record="false"
kiosk="false"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --obd-port) obd_port="${2:-}"; shift 2 ;;
    --record) record="true"; shift ;;
    --kiosk) kiosk="true"; shift ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done
if [[ -n "$obd_port" && ! "$obd_port" =~ ^/dev/[A-Za-z0-9_./-]+$ ]]; then
  echo "Choose an explicit /dev serial adapter path." >&2
  exit 2
fi
if [[ "$(uname -m)" != "aarch64" ]]; then
  echo "Expected 64-bit Raspberry Pi OS (aarch64)." >&2
  exit 1
fi
if [[ "${EUID}" -eq 0 ]]; then
  echo "Run as the target service user, not root." >&2
  exit 1
fi
if [[ "$kiosk" == "true" ]]; then
  chromium_bin="$(command -v chromium || command -v chromium-browser || true)"
  if [[ -z "$chromium_bin" ]]; then
    echo "Install Chromium in the Raspberry Pi OS desktop before enabling --kiosk." >&2
    exit 1
  fi
fi
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip bluez iproute2
python3 -m venv "${root_dir}/.venv"
"${root_dir}/.venv/bin/python" -m pip install -r "${root_dir}/requirements-obd.txt" -r "${root_dir}/requirements-ble.txt"
mkdir -p "${root_dir}/sessions"
service_file="${HOME}/.config/systemd/user/crimson-fk8.service"
mkdir -p "$(dirname "$service_file")"
cat > "$service_file" <<EOF
[Unit]
Description=Crimson FK8 local telemetry bridge
After=default.target

[Service]
Type=simple
WorkingDirectory=${root_dir}
ExecStart=${root_dir}/.venv/bin/python ${root_dir}/server.py ${obd_port:+--obd-port ${obd_port}}
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
ProtectSystem=strict

[Install]
WantedBy=default.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now crimson-fk8.service
if [[ "$record" == "true" ]]; then
  recorder_file="${HOME}/.config/systemd/user/crimson-fk8-recorder.service"
  cat > "$recorder_file" <<EOF
[Unit]
Description=Crimson FK8 persistent recorder
After=crimson-fk8.service
Requires=crimson-fk8.service

[Service]
Type=simple
WorkingDirectory=${root_dir}
ExecStart=${root_dir}/.venv/bin/python ${root_dir}/datalog.py --database ${root_dir}/sessions/fk8.sqlite --rate 1
Restart=on-failure
RestartSec=5
NoNewPrivileges=true

[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload
  systemctl --user enable --now crimson-fk8-recorder.service
fi
if [[ "$kiosk" == "true" ]]; then
  kiosk_file="${HOME}/.config/systemd/user/crimson-fk8-kiosk.service"
  cat > "$kiosk_file" <<EOF
[Unit]
Description=Crimson FK8 local fullscreen kiosk
After=crimson-fk8.service graphical-session.target
Wants=crimson-fk8.service
PartOf=graphical-session.target

[Service]
Type=simple
ExecStart=${chromium_bin} --kiosk --no-first-run --disable-session-crashed-bubble http://127.0.0.1:8765/
Restart=on-failure
RestartSec=5

[Install]
WantedBy=graphical-session.target
EOF
  systemctl --user daemon-reload
  systemctl --user enable crimson-fk8-kiosk.service
fi
echo "Local bridge installed. OBD: ${obd_port:-disabled}. Background recording: ${record}. Kiosk configured: ${kiosk}."
