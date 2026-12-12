# Remote STB

Remote STB / mini PC Linux kamu dari mana saja. Satu domain, tanpa IP publik, tanpa buka port.

Dibuat oleh **Deki_niswara**.

## Contoh tampilan

Screenshot web aslinya dengan data contoh, bukan STB orang beneran.

![Dashboard Remote STB](docs/screenshots/dashboard.png)

![Menu Kontrol dan Fitur](docs/screenshots/fitur.png)

## APK Remote STB

Unduh APK-nya di [Releases](https://github.com/Nizwarax/remote-stb/releases/latest).

Pertama dibuka, APK nanya domain STB kamu sekali, contoh `stb.domaindia.id`, lalu kesimpan. Dashboard, Terminal, dan AdGuard ada dalam satu APK, login tidak hilang tiap dibuka, dan domain bisa diganti dari menu **Ganti Domain**. Sandi admin tidak disimpan di APK.

## Fitur

- Dashboard estetik: gambar router, lampu LAN beneran, IP + tombol salin, traffic live, CPU/RAM/disk/suhu, status layanan
- Login admin (kamu yang bikin, tidak ada sandi demo/default)
- Switch WiFi hotspot, kalau hardware + driver STB kamu mendukung mode AP
- Terminal web (tetap login Linux STB kamu)
- AdGuard Home opsional di `/adguard/`
- Anti-bypass hotspot opsional: paksa DNS ke AdGuard, blokir QUIC/DoT untuk klien hotspot saja
- Menu **Kontrol & Fitur** (semua di balik login admin): daftar perangkat hotspot/LAN + tendang klien WiFi, ping, speedtest ringan lewat Cloudflare, grafik traffic WAN, restart layanan satu-satu, log layanan, backup/restore setting (tanpa sandi admin dan sandi WiFi), reboot/matikan dengan konfirmasi ketik

Rencana berikutnya (belum ada): file manager, pasang aplikasi 1 klik, jadwal WiFi, limit kecepatan per perangkat, notifikasi.

## Syarat

- STB / mini PC Armbian, Debian, atau Ubuntu (arm64, armhf, atau x86_64), sudah online dan bisa di-SSH
- Domain sendiri yang sudah masuk Cloudflare

## Pasang (1 perintah)

SSH ke STB kamu, lalu:

```bash
curl -fsSL https://raw.githubusercontent.com/Nizwarax/remote-stb/main/install.sh | sudo bash
```

Script akan nanya:

1. Domain STB kamu, contoh `stb.domaindia.id`
2. Nama pengguna + kata sandi admin dashboard
3. Pasang AdGuard Home atau tidak
4. Anti-bypass hotspot atau tidak

Lalu muncul link login Cloudflare — buka, pilih domain kamu, selesai. Tunnel dan DNS dibuat otomatis.

Sesudah itu buka `https://stb.domaindia.id`.

> Ganti `Nizwarax/remote-stb` di perintah di atas kalau repo ini kamu fork / pindah nama.
> Installer juga menerima `REMOTE_STB_REPO_RAW=https://raw.githubusercontent.com/AKUN/REPO/main`.

## Jujur soal batas

- Hotspot tidak dijamin di semua STB. Kalau WiFi tidak terdeteksi atau driver-nya tidak mendukung mode AP, dashboard bilang alasannya dan switch-nya mati. Script ini tidak compile driver WiFi spesifik diam-diam.
- DNS/AdGuard tidak bisa menghapus iklan dari domain sendiri sebuah aplikasi.
- Terminal itu akses penuh ke STB kamu. Pakai sandi admin dan sandi Linux yang kuat.

## Hapus

```bash
curl -fsSL https://raw.githubusercontent.com/Nizwarax/remote-stb/main/uninstall.sh | sudo bash
```

AdGuard, tunnel, dan record DNS Cloudflare tidak dihapus otomatis.

## Lisensi

MIT. AdGuard Home, ttyd, dan cloudflared adalah proyek masing-masing pemiliknya dan diunduh dari sumber resminya saat install.
