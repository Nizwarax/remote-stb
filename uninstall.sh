#!/usr/bin/env bash
# Remote STB - Deki_niswara
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "Jalankan dengan sudo." >&2; exit 1; }
systemctl disable --now remote-stb remote-stb-terminal cloudflared-remote-stb 2>/dev/null || true
rm -f /etc/systemd/system/remote-stb.service /etc/systemd/system/remote-stb-terminal.service /etc/systemd/system/cloudflared-remote-stb.service
systemctl daemon-reload
rm -rf /usr/local/lib/remote-stb /etc/remote-stb
echo "Remote STB dihapus. AdGuard, tunnel, dan record DNS di Cloudflare TIDAK dihapus otomatis - hapus sendiri kalau mau."
