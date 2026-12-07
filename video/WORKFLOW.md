# Workflow Video POV (animasi claymation)

Alur produksi seri "POV Jadi ___": naskah dari bos, aset dibuat di Gemini,
perakitan otomatis oleh Liz pakai `video/tools/rakit.py`.

```
 1. Naskah (bos)
      │
 2. Pecah jadi scene + shot  ──►  proyek.json            (Liz)
      │
 3. Tokoh  ── Gemini (gambar) ──►  aset/karakter/*.png   (bos)
      │
 4. Suara  ── Gemini TTS      ──►  aset/audio/*.wav      (bos)
      │
 5. Klip   ── Veo / Flow      ──►  aset/klip/*.mp4       (bos)
      │
 6. Rakit  ── rakit.py        ──►  output/*.mp4          (Liz)
      │
 7. Review & revisi → posting
```

## Struktur folder per proyek

```
video/<proyek>/
  proyek.json                 # daftar scene, shot, teks layar, timing
  prompt-karakter-gemini.md   # langkah 3
  naskah-suara-gemini-tts.md  # langkah 4
  prompt-klip-veo.md          # langkah 5
  aset/
    karakter/   # gambar tokoh dari Gemini
    audio/      # 1 file per scene (customer + barista dalam 1 file)
    klip/       # klip video per shot
    sfx/        # ambience_kafe.wav (opsional)
  output/       # hasil render (tidak di-commit)
```

`aset/` dan `output/` tidak masuk git (file besar). Simpan cadangannya di Drive.

## Langkah detail

### 1–2. Naskah → proyek.json (Liz)
- Tiap scene skakmat = 2 shot: **A** customer komplain (dari belakang bahu
  barista), **B** close-up barista menjawab. Hook dan penutup = 1 shot.
- Veo cuma ±8 detik per klip, jadi kalimat skakmat yang panjang dipecah
  ke 2 klip (`b1`, `b2`) yang disambung otomatis.
- Liz bikin ketiga file prompt (langkah 3–5) dari naskah.

### 3. Tokoh (bos, di Gemini)
- Satu chat Gemini untuk semua tokoh biar gaya seragam.
- Tiap tokoh: badan penuh + close-up wajah. Tokoh utama + tampak belakang.

### 4. Suara (bos, di Google AI Studio → Generate speech)
- Mode multi-speaker, speaker `Arsya` + `Customer`. **Suara Arsya dikunci**
  sama di semua scene.
- Satu file per scene. Jeda sebelum skakmat **tidak perlu diatur**:
  `rakit.py` mencari jeda otomatis dan menggantinya jadi tepat 0,5 detik.

### 5. Klip (bos, di Google Flow / Gemini Veo)
- Lampirkan gambar tokoh sebagai referensi, rasio 9:16.
- Suara bawaan Veo dibuang. Kalimat di prompt cuma biar mulutnya gerak.
- Nama file harus persis sama dengan di `proyek.json`.

### 6. Rakit (Liz)
```bash
# cek aset apa yang belum ada
python3 video/tools/rakit.py video/barista/proyek.json --cek

# preview tempo + teks walau aset belum lengkap (kartu warna sebagai placeholder)
python3 video/tools/rakit.py video/barista/proyek.json --animatik

# render final (semua aset harus ada)
python3 video/tools/rakit.py video/barista/proyek.json
```
Yang dikerjakan otomatis:
- potong audio dialog, sisipkan jeda 0,5 dtk sebelum skakmat
- crop/scale klip ke 1080×1920, 30 fps; klip kepanjangan dipotong,
  kependekan ditahan di frame terakhir
- teks layar (huruf besar, putih bergaris hitam) selama skakmat
- layar hitam 0,3 dtk antar scene, 1 dtk di akhir
- ambience kafe pelan di bawah dialog (kalau `aset/sfx/ambience_kafe.wav` ada)
- normalisasi loudness −14 LUFS (standar Reels/TikTok)

### 7. Revisi
Atur di `proyek.json` tanpa generate ulang:
- `tahan`: detik diam di akhir scene (mis. hook ditahan 2 detik)
- `potong`: `[mulai, selesai]` kalau jeda otomatis salah deteksi
- `teks`, `posisi_teks` (`atas`/bawah), `jeda_skakmat`, `jeda_hitam`
- klip jelek → generate ulang klip itu saja, render ulang (±1 menit)

## Kebutuhan
`ffmpeg` (dengan drawtext, ≥ 6.1) dan Python 3.12+. Tidak perlu library tambahan.

## Jalur tanpa klip video: `render_pov.py` (gaya claymation cut-out)

Dipakai untuk "POV Jadi Barista" karena klip Veo belum ada. Bahannya cuma gambar
tokoh Gemini, latar kafe, dan audio per kalimat.

1. Potong latar abu-abu tokoh:
   `python3 video/tools/potong_latar.py video/barista/aset/karakter video/barista/aset/potong`
2. Latar kafe (`aset/latar/kafe_depan.png`, `kafe_bar.png`) dan SFX (`aset/sfx/`:
   ambience, boom, pop, whoosh) dari ElevenLabs.
3. Atur `adegan.json`:
   - per scene: `sampai` (potong buntut kalimat), `skakmat` (awal kalimat skakmat),
     `punch` (detik kata makian), semuanya dalam detik file audio asli (timestamp per kata ElevenLabs)
   - layout customer: `lebar`, `atas`, `latar_x`; `warna` = seberapa sore/oranye
   - `tempo` (1.06), `jeda_dialog`, `jeda_skakmat` (0.5 dtk persis sebelum skakmat)
4. Cek lalu render:
   ```
   python3 video/tools/render_pov.py video/barista/adegan.json --cek   # contact sheet, ±30 dtk
   python3 video/tools/render_pov.py video/barista/adegan.json         # penuh, ±10 menit
   ```
   Hasil: `output/pov-barista.mp4` (besar, crf 17). Versi kirim (±90 MB):
   `ffmpeg -i pov-barista.mp4 -c:v libx264 -preset slow -crf 21 -maxrate 7M -bufsize 14M -c:a aac -b:a 192k -movflags +faststart pov-barista-final.mp4`

Butuh `pip install scipy` (untuk `potong_latar.py`).
