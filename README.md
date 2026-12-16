# Tema 9 — API Presensi dengan Nginx Load Balancer

Stack ini berisi satu Nginx dan dua backend identik. Backend memberi respons API statis/mock, menambahkan ID backend pada respons, dan tidak menyimpan data presensi. Tidak ada database.

## Susunan layanan

```text
Laptop anggota (browser / k6)
          │ Tailscale
          ▼
CT 106: IP Tailscale, port 8080
          │
          ▼
        Nginx
       /     \
      ▼       ▼
 backend1  backend2
```

Docker Compose v1.29 mengelola ketiga container. Backend hanya terhubung ke jaringan Compose; port klien dipublikasikan oleh Nginx saja. Metode Nginx saat ini round-robin (metode default). Passive failure handling menggunakan `max_fails=1` dan `fail_timeout=5s`.

## Prasyarat

- Docker Engine 20.10.x dan `docker-compose` 1.29.x di CT/LXC Debian.
- Fitur Nesting aktif di LXC.
- Tailscale aktif di dalam CT jika anggota akan mengakses dari luar LAN.
- Port 8080 pada IP Tailscale CT tersedia.

## Siapkan binding Tailscale

Salin `.env.example` menjadi `.env`, lalu ganti `NGINX_BIND_IP` dengan alamat IPv4 Tailscale CT yang ditampilkan oleh `tailscale ip -4`. Binding port Docker diarahkan hanya ke alamat tersebut. Jangan memasukkan password ke `.env`.

Contoh format `.env`:

```dotenv
NGINX_BIND_IP=100.x.y.z
NGINX_CONFIG_FILE=./nginx/nginx.conf
```

Pastikan alamat itu masih terpasang pada CT sebelum Compose dijalankan. Jika Tailscale belum tersedia, selesaikan akses Tailscale dulu; nilai default `127.0.0.1` hanya dapat diakses dari CT sendiri.

## Jalankan stack

Jalankan perintah dari direktori yang berisi `docker-compose.yml`:

```bash
docker-compose config
docker-compose build
docker-compose up -d
docker-compose ps
docker-compose logs --tail=50 nginx backend1 backend2
```

Periksa konfigurasi Nginx di dalam container:

```bash
docker-compose exec nginx nginx -t
```

## Endpoint API

- `GET /health` — status backend dan ID yang menjawab.
- `GET /api/presensi` — data kelas demo statis.
- `POST /api/presensi` — menerima payload JSON demo dan membalas `202` dengan `persisted: false`; tidak menyimpan payload.

Kirim hanya data sintetis. Respons juga menyertakan header `X-Backend-ID` agar distribusi mudah dibuktikan.

Contoh pemeriksaan dari laptop anggota setelah binding Tailscale siap:

```bash
curl http://<IP-TAILSCALE-CT>:8080/health
curl http://<IP-TAILSCALE-CT>:8080/api/presensi
```

Untuk melihat pembagian request dan kegagalan upstream:

```bash
docker-compose logs -f nginx
```

Format access log menampilkan `$upstream_addr` dan `$upstream_status`.

## Baseline satu backend dan mode dua backend

Untuk baseline performa, ubah `NGINX_CONFIG_FILE` di `.env` menjadi `./nginx/nginx.single.conf`, lalu terapkan hanya layanan Nginx:

```bash
docker-compose up -d --force-recreate nginx
docker-compose exec nginx nginx -t
```

Jalankan uji k6 baseline. Untuk mode dua backend, ubah kembali nilainya menjadi `./nginx/nginx.conf`, jalankan perintah recreate yang sama, lalu ulangi k6 dengan parameter identik. Jangan menjadikan backend yang sengaja dimatikan sebagai baseline.

## Uji kegagalan

Uji kegagalan terpisah dari perbandingan performa: gunakan konfigurasi dua backend, hentikan satu backend, amati request dan log Nginx, lalu nyalakan kembali backend tersebut.

```bash
docker-compose stop backend1
docker-compose start backend1
```

Passive failure handling bukan health check aktif yang kontinu. Setelah request gagal, Nginx menghindari backend itu selama jendela `fail_timeout`; request yang sedang mencoba backend dapat mengalami kegagalan awal sesuai kondisi dan timeout.

## Hentikan stack proyek ini

Jalankan dari direktori proyek ini:

```bash
docker-compose down
```

Perintah ini ditujukan hanya untuk layanan yang didefinisikan dalam `docker-compose.yml` proyek ini.
