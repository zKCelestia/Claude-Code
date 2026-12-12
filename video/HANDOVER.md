# Serah terima: video explainer IG @arsyacassano

Ditulis Liz (sesi "EXPLAINER CONTENT"), 12 Des 2026. Untuk Claude yang melanjutkan (Claude Duet).
Baca juga `CLAUDE.md` di root repo: panggil pemilik **bos**, namamu **Liz**, Bahasa Indonesia santai.

## Posisi kode

- Repo `zkcelestia/claude-code`, branch **`claude/loving-goldberg-apqy1r`** (semua kerjaan sudah di-push, commit terakhir `5319e04`).
- Belum ada PR. Jangan bikin PR kecuali bos minta.

## Apa yang dikerjakan

Bos bikin Reels vertikal 9:16 (explainer/komedi) untuk IG **@arsyacassano**:
karakter 3D anime bos (pose PNG), kartu info, caption per kata, narasi pakai suara bos di ElevenLabs.
Biasanya bos kirim **PDF naskah** (sering dari Muse AI) + **foto pose**. Liz bikin:
video (`out.mp4`), thumbnail (`thumbnail.jpg`), caption IG (`CAPTION.md`), daftar sumber (`SUMBER.md`).

Panduan lengkap: `.claude/skills/video-explainer/SKILL.md` (salinan: `video/SKILL-video-explainer.md`),
`video/WORKFLOW.md`, `video/KONSEP-NASKAH.md`.

## Alur singkat per video

1. Baca naskah. Cek fakta sendiri dan hormati daftar "Yang TIDAK boleh diklaim" di naskah. Tandai klaim yang cuma dari naskah.
2. Narasi: ElevenLabs `creative_generate_speech`, voice **ARSYACASSANO** `mwOnF2xepZB583o9934h`, model `eleven_v4`. Jangan retry (tiap call = kredit).
3. Timing kata: `python3 video/explainer/wtimes.py <proj>/assets/narasi.mp3 <proj>/data/whisper.json`.
4. Pose: full-body pakai `video/explainer/cutout_pose2.py src.jpg dst.png`, setengah badan pakai `cutout_pose.py`. Cek di latar hijau sebelum render.
5. `spec.json` → `python3 video/explainer/build.py <proj>/spec.json` → `index.html`.
6. HyperFrames: `node .claude/skills/hyperframes/scripts/plugin-cli.mjs check|snapshot --at t1,t2|render --quality looks -o out_raw.mp4` (render >2 menit, jalankan di background).
7. Loudness: `ffmpeg -i out_raw.mp4 -c:v copy -af loudnorm=I=-15:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 out.mp4`, ukur pakai `ebur128=peak=true`. Bilang ke bos ini **diukur, bukan didengar**.
8. Thumbnail di `<proj>/thumb/index.html` → snapshot → `thumbnail.jpg`. Cek potongan grid 3:4 (y 240–1680).
9. Commit + push, kirim file ke bos.

## Pengaturan yang sekarang dipakai (gaya v2, contoh: `video/polyester/spec.json`)

- `"style": "v2"`: header progress bar + badge handle dengan avatar, judul lower-third, caption putih ber-stroke (kata aktif kuning), latar **cerah** per bab (bos nggak suka latar gelap).
- `"pose_fit": "auto"`: ukuran kepala semua pose disamakan, karakter dinaikkan. Wajib, kalau tidak pose full-body keliatan kecil dan subtitle nutup muka.
- `"sfx_pack"`: 10 SFX ElevenLabs di `video/polyester/assets/sfx/*.mp3` (hit, swish, pop2, tick, levelup, scratch2, kaching, riser, sting, ding) dipetakan per momen. Override per item/pose/meme: `"sfx": "nama" | ["a","b"] | "none"`. Salin folder + blok `sfx_pack` untuk video baru.
- Jenis kartu: heading, line, small, strike, row, badge, stamp, slam, paper, chips, step, stat, person, search, illus, big, emoji, check, dm, chart, `scratch`, `meter`, **`shot`** (foto/screenshot asli; `foil`, `half`, `w`, `caption`).
- Meme reaction wajib di tiap video (template pakai karakter bos, tanpa logo brand/foto orang asli).
- Di layout classic, kartu jangan lewat sekitar y 1050 (muka karakter ketutup).

## Aturan tetap dari bos

- ElevenLabs **cuma** untuk narasi dan SFX, **jangan musik**. Musik pakai ulang: `memecoin/assets/music_lofi.mp3`, `memecoin/assets/music.mp3`, `quantum/assets/music.mp3`, `btc/assets/music.mp3`.
- Selalu konfirmasi ke bos sebelum posting apa pun ke publik.
- Jangan minta/menempel rahasia di chat. Upload `bbbe119e`/`cf2a6c3e` berisi screenshot API key: jangan dipakai/dipublikasikan.
- Info pribadi di screenshot (Discord, email, nama akun) di-crop/blur kecuali bos bilang boleh.
- Lampiran di PDF Muse cuma path file (`workspace/user/media_library/...`), fotonya nggak ikut. Minta bos kirim langsung di chat.

## Status proyek terakhir: `video/polyester/` (3× menang scratch, total $60)

Selesai dan sudah dikirim ke bos: video 63,2 detik (−16,1 LUFS, peak −1,3 dBFS), thumbnail, caption, sumber.
- Kartu gosok bab 1–2 pakai screenshot asli (IMG_3121, IMG_2696, IMG_2218). Bab 4 pakai panel VIP asli (IMG_3143), di-crop tanpa nama akun/X/Discord.
- Terbuka:
  - Narasi bilang volume **$17,9 jt**, screenshot terbaru **$18,2 jt**. Di layar ada keterangan kecil. Bos belum jawab mau narasi diulang atau tidak. `CAPTION.md` masih menulis $17,9 juta.
  - Screenshot saldo ($253) dan open orders belum dikirim bos; baris saldo masih teks dari naskah.
  - Belum diposting (tunggu bos).

## Catatan file

- `out.mp4`, `out_raw.mp4`, `.hyperframes/`, `render.log` di-gitignore: video final **tidak** ada di repo, bisa dirender ulang dari `index.html`.
- Foto upload bos ada di `/root/.claude/uploads/...` sesi lama dan tidak ikut pindah. Yang dipakai sudah disalin ke `assets/` proyek dan di-commit.

## Proyek lain di `video/`

`btc`, `kurs`, `kurs2`, `memecoin`, `quantum`, `papua`, `bsu`, `polyester` (selesai), `demo`, `explainer` (generator).
