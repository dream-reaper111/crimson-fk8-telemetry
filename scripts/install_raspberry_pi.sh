#!/usr/bin/env bash
set -euo pipefail
root_dir="$(cd "$(dirname "$0")/.." && pwd)"
if [[ "$(uname -m)" != "aarch64" ]]; then
  echo "Expected 64-bit Raspberry Pi OS (aarch64)." >&2
  exit 1
fi
if [[ "${EUID}" -eq 0 ]]; then
  echo "Run as the target service user, not root." >&2
  exit 1
fi
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip bluez iproute2
python3 -m venv "${root_dir}/.venv"
"${root_dir}/.venv/bin/python" -m pip install -r "${root_dir}/requirements-obd.txt" -r "${root_dir}/requirements-ble.txt"
service_file="${HOME}/.config/systemd/user/crimson-fk8.service"
mkdir -p "$(dirname "$service_file")"
cat > "$service_file" <<EOF
[Unit]
Description=Crimson FK8 local telemetry bridge
After=default.target

[Service]
Type=simple
WorkingDirectory=${root_dir}
ExecStart=${root_dir}/.venv/bin/python ${root_dir}/server.py
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=read-only

[Install]
WantedBy=default.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now crimson-fk8.service
echo "Local bridge installed. OBD remains disabled until an explicit adapter port is configured."
