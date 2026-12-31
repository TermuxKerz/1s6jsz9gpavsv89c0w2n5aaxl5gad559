# Arahan proyek

## 1. Pasang lirik word-sync
File-nya udah ada di repo lu (`lirik-wordsync.txt`). Di folder proyek jalankan:

```bash
curl -fsSL https://raw.githubusercontent.com/TermuxKerz/NgapainSihJirBelajarrepo/HEAD/lirik-wordsync.txt -o lirik.lrc
python cek_lirik.py
```
Kalau lu lupa, workflow GitHub otomatis ambil sendiri.

## 2. Format
`<kata:mulai:selesai|kata:mulai:selesai>` , waktu dalam detik lagu.
**Waktu lagu = detik video + 49.5**

| Detik video | Adegan | Waktu di file |
|---|---|---|
| 0–8 | pelukan | 49.8–57.5 |
| 8–13 | gedung | 58–63 |
| 13–20 | rooftop, telepon | 63.7–68.3 |
| 20–29 | billboard, taksi | 68.4–75.9 |
| 29–37 | dalam taksi | 76.9–85.5 |
| 37–43 | terowongan | 87.4–93 |
| 43–49 | ending | 93.2–98 |

- Ganti bagian `kata` untuk ubah teks.
- Detik 0–8: waktu muncul ikut angka `mulai`.
- Setelahnya: kata diambil per rentang waktu, waktu muncul diatur di `parts2.py` (`t0=`).

## 3. Render
```bash
gh workflow run render.yml -f step=4   # preview 30fps, cek dulu
gh workflow run render.yml -f step=1   # final 120fps
gh run download -n video
```
Suara (opsional): `ffmpeg -i 1000660026.mp4 -vn -c:a copy audio.m4a`

Repo public: jangan commit `audio.m4a`. 120fps = 5908 frame, repo private bisa habis kuota.

## 4. Skin
- `cowo.png` = skin lu (tokoh utama), `elaina.png` = cewek
- `npc1`–`npc6` = Steve, Alex, Kai, Sunny, Efe, Noor (pejalan kaki, semua kepakai)

## 5. Peta slot teks (untuk AI yang mengatur)
Aturan:
- Jangan ubah angka waktu di file lirik. Ambil kata sesuai slot di bawah.
- "Muncul/Hilang" = detik VIDEO. Rentang file = detik LAGU (video + 49.5).
- Rentang ditulis [mulai, selesai): kata diambil kalau waktu mulainya masuk rentang.
- Slot A diambil berdasarkan urutan kata sejak detik lagu 49.8, slot lain berdasarkan rentang waktu.
- Ubah waktu muncul slot B-H di `parts2.py` (angka `t0=` / `t1=`).
- Setelah mengubah, jalankan `python cek_lirik.py`, lalu render still di detik slot itu:
  `python full.py --stills 3.4,17.5 --res 720 --samples 12`

### A. Detik 0-7.7 (di `full.py`)
| ID | Kata ke- | Muncul | Hilang | Tempat / gaya |
|---|---|---|---|---|
| A1 | 1-3 | 0.00 | 1.95 | judul merah di blok kulit, huruf besar |
| A2 | 4-5 | 1.59 | 7.7 | lengan cowok, tinta gelap |
| A3 | 6-7 | 2.46 | 7.7 | lengan cowok, merah menyala |
| A4 | 8 | 3.31 | 5.95 | melayang, kecil |
| A5 | 9 | 3.75 | 5.95 | melayang atas + pantulan |
| A6 | 10 | 4.21 | 5.95 | melayang kanan bawah |
| A7 | 11 | 4.63 | 5.95 | melayang depan, besar |
| A8 | 12 | 5.03 | 5.95 | melayang kiri |
| A9 | 13 | 5.80 | 7.7 | kata raksasa merah + pantulan |

### B-H. Detik 8-49 (di `parts2.py`)
| ID | Rentang file | Jml kata | Muncul | Hilang | Tempat / gaya |
|---|---|---|---|---|---|
| B1 | 58.0-59.5 | 4 | 8.4 | 12.6 | gedung, emas (hanya kata terakhir) |
| B2 | 59.5-62.9 | 4 | 9.8 | 12.6 | spanduk gedung (tanpa kata terakhir) |
| B3 | 60.3-63 | 1 | 10.8 | 12.6 | papan atap (kata terakhir) |
| C1 | 63.7-65.0 | 4 | 13.0 | 14.6 | rooftop, satu baris |
| C2 | 63.7-65.9 | 4 | 14.6 | 16.0 | rooftop, merah bertumpuk |
| D1 | 65.8-66.3 | 1 | 16.4 | 20.0 | atas telepon, merah |
| D2 | 66.3-67.2 | 1 | 16.5 | 20.0 | layar telepon |
| D3 | 67.0-67.4 | 1 | 17.6 | 20.0 | stiker merah |
| D4 | 67.4-68.3 | 2 | 17.6 | 20.0 | stiker kuning |
| E1 | 68.4-70.1 | 2 | 20.0 | 21.0 | billboard, merah |
| E2 | 70.1-73.3 | 5 | 21.0 | 25.6 | billboard, putih |
| E3 | 73.3-74.1 | 4 | 26.0 | 27.0 | jendela taksi |
| E4 | 73.3-75.9 | 5 | 27.0 | 29.0 | jendela taksi |
| F1 | 76.9-79.0 | 6 | 28.9 | 37.0 | layar TV taksi |
| F2 | 79.0-80.1 | 3 | 29.5 | 30.6 | jendela taksi dalam |
| F3 | 80.1-81.1 | 2 | 30.6 | 31.6 | jendela taksi dalam |
| F4 | 81.1-83.5 | 1 | 31.6 | 34.0 | jendela taksi dalam |
| F5 | 83.8-85.5 | 5 | 34.4 | 37.0 | vertikal, maks 5 huruf, jeda 0.15 |
| G1 | 87.4-88.5 | 5 | 38.0 | 39.0 | atas taksi |
| G2 | 88.5-89.1 | 1 | 39.0 | 40.0 | atas taksi |
| G3 | 89.1-90.6 | 2 | 40.0 | 41.0 | atas taksi |
| G4 | 90.9-91.1 | 1 | 37.0 | 43.3 | rambu 1 |
| G5 | 91.1-91.25 | 1 | 37.0 | 43.3 | rambu 2 |
| G6 | 91.25-91.45 | 1 | 37.0 | 43.3 | rambu 3 |
| G7 | 91.45-91.7 | 1 | 37.0 | 43.3 | rambu 4 |
| G8 | 91.7-92.5 | 1 | 37.0 | 43.3 | rambu 5 |
| H1 | 93.2-94.4 | 2 | 43.8 | 45.2 | ruang putih, maks 4 huruf, jeda 0.2 |
| H2 | 94.4-98 | 5 | 45.2 | 49.23 | lengan, vertikal, maks 5 huruf, jeda 0.35 |
