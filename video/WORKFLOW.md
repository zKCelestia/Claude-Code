# Workflow video explainer (gaya kartu + karakter + caption per kata)

Contoh lengkap: `video/btc/` (Bitcoin rebound $47 ribu, 75 detik, 6 bab).

| # | Tahap | Siapa / alat | Hasil |
|---|---|---|---|
| 1 | Naskah per bab + fakta bersumber | Bos (atau Liz) | PDF/teks: judul bab, narasi, teks layar |
| 2 | Narasi suara Bos | ElevenLabs, suara `ARSYACASSANO` (`mwOnF2xepZB583o9934h`), model `eleven_v4` | `assets/narasi.mp3` |
| 3 | Timing per kata | Whisper lokal (`faster-whisper`, model `small`, bahasa `id`) | `data/whisper.json` |
| 4 | Pose karakter | Render 3D Bos, latar abu polos → cutout otomatis | `assets/pose/*.png` |
| 5 | Spec video | `spec.json`: bab, warna, isi kartu, pose per kalimat, zoom | `spec.json` |
| 6 | Susun komposisi | `python video/explainer/build.py <proyek>/spec.json` | `index.html` (HyperFrames) |
| 7 | Cek + render | HyperFrames `check`, `snapshot`, `render --quality looks` | `out.mp4` |

## Isi spec.json per bab
- `narration`: teks narasi persis seperti yang dibacakan (caption memakai teks ini, timing dari Whisper).
- `card`: daftar item, masing-masing muncul saat frasa `at` diucapkan.
  Jenis: `heading`, `line`, `small`, `strike` (+`strike_at`), `row` (label/value), `badge`, `stamp`, `chart` (+`up_at`).
  Warna teks: `[g]hijau[/g]`, `[r]merah[/r]`, `[y]stabilo[/y]`.
- `poses`: `{"at": "frasa", "pose": "nama"}`; `"_start"` untuk awal bab.
- `zoom`: `{"at": "frasa", "hold": detik}` → kamera mendekat + meja naik.

## Pose yang tersedia
`point` (nunjuk ke atas), `open` (telapak terbuka), `shock` (kaget), `think` (mikir),
`stop` (telapak stop), `you` (nunjuk penonton), `shrug` (angkat bahu), `cross` (tangan menyilang).

## Perintah
```bash
# timing kata (sekali per narasi)
python3 video/explainer/wtimes.py video/btc/assets/narasi.mp3 video/btc/data/whisper.json
# susun + render
python3 video/explainer/build.py video/btc/spec.json
cd video/btc && node ../../.claude/skills/hyperframes/scripts/plugin-cli.mjs render --quality looks -o out.mp4
```
