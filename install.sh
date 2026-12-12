#!/usr/bin/env bash
# Remote STB - Deki_niswara
# Pasang dashboard + terminal + AdGuard (opsi) + Cloudflare Tunnel di STB/mini PC Linux.
set -euo pipefail

REPO_RAW="${REMOTE_STB_REPO_RAW:-https://raw.githubusercontent.com/Nizwarax/remote-stb/main}"
CFG=/etc/remote-stb
LIB=/usr/local/lib/remote-stb
DASH_PORT=8787
TTYD_PORT=7681

say(){ printf '\n%s\n' "$*"; }
die(){ printf '\nGAGAL: %s\n' "$*" >&2; exit 1; }
ask(){ # ask "pertanyaan" "default"
  local q="$1" d="${2:-}" a=""
  if [ -n "$d" ]; then printf '%s [%s]: ' "$q" "$d" > /dev/tty; else printf '%s: ' "$q" > /dev/tty; fi
  IFS= read -r a < /dev/tty || true
  printf '%s' "${a:-$d}"
}
yesno(){ # yesno "pertanyaan" y|n
  local a; a="$(ask "$1 (y/n)" "$2")"
  case "${a,,}" in y|ya|yes) return 0;; *) return 1;; esac
}

[ "$(id -u)" = 0 ] || die "Jalankan dengan sudo. Contoh: curl -fsSL $REPO_RAW/install.sh | sudo bash"
[ -e /dev/tty ] || die "Butuh terminal interaktif (SSH langsung ke STB, jangan dari cron)."
command -v systemctl >/dev/null || die "Butuh systemd (Armbian/Debian/Ubuntu)."
command -v apt-get >/dev/null || die "Butuh apt (Armbian/Debian/Ubuntu)."

case "$(uname -m)" in
  aarch64|arm64) CF_ARCH=arm64; TTYD_ARCH=aarch64;;
  armv7l|armv6l|armhf) CF_ARCH=arm; TTYD_ARCH=arm;;
  x86_64|amd64) CF_ARCH=amd64; TTYD_ARCH=x86_64;;
  *) die "Arsitektur $(uname -m) belum didukung. Yang didukung: arm64, armhf, x86_64.";;
esac

say "=== Remote STB - Deki_niswara ==="
say "Syarat: domain kamu sudah di Cloudflare. Nanti muncul link login Cloudflare, klik sekali."

OLD_DOMAIN=""
[ -f "$CFG/config.json" ] && OLD_DOMAIN="$(python3 -c "import json;print(json.load(open('$CFG/config.json')).get('domain',''))" 2>/dev/null || true)"
DOMAIN="$(ask 'Domain STB kamu (contoh stb.domaindia.id)' "$OLD_DOMAIN")"
DOMAIN="${DOMAIN#https://}"; DOMAIN="${DOMAIN#http://}"; DOMAIN="${DOMAIN%%/*}"; DOMAIN="${DOMAIN,,}"
[[ "$DOMAIN" =~ ^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$ ]] || die "Domain tidak valid: $DOMAIN"

mkdir -p "$CFG" "$LIB"; chmod 700 "$CFG"

if [ -f "$CFG/admin.json" ] && ! yesno "Login admin sudah ada. Ganti pengguna/sandi?" n; then
  say "Login admin lama dipakai."
else
  ADMIN_USER="$(ask 'Nama pengguna admin dashboard' '')"
  [ -n "$ADMIN_USER" ] || die "Nama pengguna wajib diisi. Tidak ada akun demo/default."
  while :; do
    printf 'Kata sandi admin (min. 8, tidak tampil): ' > /dev/tty; IFS= read -rs PW1 < /dev/tty; printf '\n' > /dev/tty
    printf 'Ulangi kata sandi: ' > /dev/tty; IFS= read -rs PW2 < /dev/tty; printf '\n' > /dev/tty
    [ "${#PW1}" -ge 8 ] || { say "Terlalu pendek, minimal 8 karakter."; continue; }
    [ "$PW1" = "$PW2" ] || { say "Sandi tidak sama, ulangi."; continue; }
    break
  done
  printf '%s' "$PW1" | ADMIN_USER="$ADMIN_USER" CFG="$CFG" python3 -c '
import hashlib,json,os,secrets,sys
pw=sys.stdin.read(); salt=secrets.token_bytes(16); it=600000
o={"user":os.environ["ADMIN_USER"],"salt":salt.hex(),"iterations":it,
   "hash":hashlib.pbkdf2_hmac("sha256",pw.encode(),salt,it).hex()}
p=os.environ["CFG"]+"/admin.json"; open(p,"w").write(json.dumps(o)); os.chmod(p,0o600)'
  unset PW1 PW2
fi

WANT_ADGUARD=0; yesno "Pasang AdGuard Home sekalian?" y && WANT_ADGUARD=1
ANTIBYPASS=0
if yesno "Anti-bypass hotspot? (paksa DNS ke AdGuard, blokir QUIC/DoT untuk klien hotspot saja)" n; then ANTIBYPASS=1; fi

for p in "$DASH_PORT" "$TTYD_PORT"; do
  if command -v ss >/dev/null && ss -ltn "sport = :$p" | grep -q LISTEN; then
    systemctl is-active --quiet remote-stb || systemctl is-active --quiet remote-stb-terminal || \
      die "Port $p sudah dipakai program lain. Matikan dulu program itu, lalu jalankan lagi."
  fi
done

say "Memasang dependensi ringan..."
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq python3 curl ca-certificates iproute2 iw hostapd dnsmasq-base iptables rfkill procps >/dev/null
systemctl disable --now hostapd 2>/dev/null || true

if ! command -v ttyd >/dev/null; then
  apt-get install -y -qq ttyd >/dev/null 2>&1 || true
fi
if ! command -v ttyd >/dev/null; then
  say "Mengunduh ttyd resmi..."
  curl -fsSL "https://github.com/tsl0922/ttyd/releases/latest/download/ttyd.$TTYD_ARCH" -o /usr/local/bin/ttyd \
    || die "Gagal unduh ttyd untuk $(uname -m)."
  chmod +x /usr/local/bin/ttyd
fi

# File web: pakai file lokal kalau install.sh dijalankan dari folder repo, selain itu dari GitHub.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-.}")" 2>/dev/null && pwd || echo .)"
if [ -f "$SCRIPT_DIR/remote-stb.py" ] && [ -t 0 ]; then
  cp "$SCRIPT_DIR/remote-stb.py" "$LIB/remote-stb.py"
else
  curl -fsSL "$REPO_RAW/remote-stb.py" -o "$LIB/remote-stb.py" || die "Gagal unduh remote-stb.py dari $REPO_RAW"
fi
chmod 755 "$LIB/remote-stb.py"
python3 -m py_compile "$LIB/remote-stb.py"

DOMAIN="$DOMAIN" ANTIBYPASS="$ANTIBYPASS" WANT_ADGUARD="$WANT_ADGUARD" CFG="$CFG" python3 -c '
import json,os
p=os.environ["CFG"]+"/config.json"
o={"domain":os.environ["DOMAIN"],"antibypass":os.environ["ANTIBYPASS"]=="1","adguard":os.environ["WANT_ADGUARD"]=="1"}
open(p,"w").write(json.dumps(o)); os.chmod(p,0o600)'

cat > /etc/systemd/system/remote-stb.service <<EOF
[Unit]
Description=Remote STB dashboard
After=network-online.target
Wants=network-online.target
[Service]
ExecStart=/usr/bin/python3 $LIB/remote-stb.py
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
EOF

cat > /etc/systemd/system/remote-stb-terminal.service <<EOF
[Unit]
Description=Remote STB terminal
After=network.target
[Service]
ExecStart=$(command -v ttyd) -i 127.0.0.1 -p $TTYD_PORT -b /terminal -W login
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
EOF

if [ "$WANT_ADGUARD" = 1 ] && ! systemctl list-unit-files AdGuardHome.service 2>/dev/null | grep -q AdGuardHome; then
  say "Memasang AdGuard Home resmi..."
  if systemctl is-active --quiet systemd-resolved; then
    mkdir -p /etc/systemd/resolved.conf.d
    printf '[Resolve]\nDNS=1.1.1.1\nDNSStubListener=no\n' > /etc/systemd/resolved.conf.d/remote-stb-adguard.conf
    ln -sf /run/systemd/resolve/resolv.conf /etc/resolv.conf
    systemctl restart systemd-resolved || true
  fi
  curl -s -S -L https://raw.githubusercontent.com/AdguardTeam/AdGuardHome/master/scripts/install.sh | sh -s -- -v \
    || die "Install AdGuard gagal. Dashboard belum ditunnel; jalankan installer lagi atau pilih tanpa AdGuard."
fi

if ! command -v cloudflared >/dev/null; then
  say "Mengunduh cloudflared resmi..."
  curl -fsSL "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-$CF_ARCH" -o /usr/local/bin/cloudflared \
    || die "Gagal unduh cloudflared."
  chmod +x /usr/local/bin/cloudflared
fi

export HOME=/root
if [ ! -f /root/.cloudflared/cert.pem ]; then
  say "Login Cloudflare: buka link yang muncul, pilih domain kamu, lalu balik ke sini."
  cloudflared tunnel login < /dev/tty > /dev/tty 2>&1 || die "Login Cloudflare gagal/batal."
fi

TUNNEL_ID="$(cloudflared tunnel list --output json 2>/dev/null | python3 -c '
import json,sys
try: a=json.load(sys.stdin)
except Exception: a=[]
print(next((x["id"] for x in a if x.get("name")=="remote-stb"),""))')"
if [ -z "$TUNNEL_ID" ]; then
  cloudflared tunnel create remote-stb > /dev/tty 2>&1 || die "Gagal membuat tunnel remote-stb."
  TUNNEL_ID="$(cloudflared tunnel list --output json | python3 -c '
import json,sys
a=json.load(sys.stdin); print(next((x["id"] for x in a if x.get("name")=="remote-stb"),""))')"
fi
[ -n "$TUNNEL_ID" ] || die "Tunnel remote-stb tidak ditemukan sesudah dibuat."
[ -f "/root/.cloudflared/$TUNNEL_ID.json" ] || die "File kredensial tunnel tidak ada di STB ini. Hapus tunnel remote-stb di Cloudflare lalu jalankan lagi."
cp "/root/.cloudflared/$TUNNEL_ID.json" "$CFG/tunnel.json"; chmod 600 "$CFG/tunnel.json"

say "Mengarahkan $DOMAIN ke STB ini..."
cloudflared tunnel route dns --overwrite-dns remote-stb "$DOMAIN" > /dev/tty 2>&1 \
  || die "Gagal membuat DNS $DOMAIN. Pastikan domain itu ada di akun Cloudflare yang barusan login."

cat > "$CFG/cloudflared.yml" <<EOF
tunnel: $TUNNEL_ID
credentials-file: $CFG/tunnel.json
ingress:
  - hostname: $DOMAIN
    service: http://127.0.0.1:$DASH_PORT
  - service: http_status:404
EOF
chmod 600 "$CFG/cloudflared.yml"

cat > /etc/systemd/system/cloudflared-remote-stb.service <<EOF
[Unit]
Description=Remote STB Cloudflare Tunnel
After=network-online.target remote-stb.service
Wants=network-online.target
[Service]
ExecStart=$(command -v cloudflared) --config $CFG/cloudflared.yml tunnel run
Restart=always
RestartSec=5
[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now remote-stb remote-stb-terminal cloudflared-remote-stb >/dev/null
sleep 2
for s in remote-stb remote-stb-terminal cloudflared-remote-stb; do
  systemctl is-active --quiet "$s" || die "Layanan $s tidak jalan. Cek: journalctl -u $s -n 50"
done

say "BERES. Buka https://$DOMAIN"
say "Login pakai admin yang barusan kamu buat. Terminal tetap minta login Linux STB kamu."
[ "$WANT_ADGUARD" = 1 ] && say "AdGuard: https://$DOMAIN/adguard/ (pertama kali selesaikan wizard-nya)."
say "Hotspot hanya bisa kalau WiFi STB kamu terdeteksi dan driver-nya mendukung mode AP."
