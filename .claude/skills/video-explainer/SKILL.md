---
name: video-explainer
description: Bikin video vertikal 9:16 gaya explainer/komedi untuk IG Reels @arsyacassano. Pakai kartu info, karakter anime 3D milik bos yang ganti pose, caption per kata, narasi suara bos (ElevenLabs ARSYACASSANO), dan render HyperFrames. Juga bikin thumbnail dan caption IG. Pakai skill ini kalau bos kirim naskah (PDF/teks) dan/atau pose, minta video dari link berita/postingan, atau minta thumbnail/caption.
---

# Video explainer @arsyacassano

Panggil pemilik **bos**, ngobrol santai pakai Bahasa Indonesia. Bos nggak mau bot: semua dikerjakan langsung di chat, hasil MP4 dikirim ke chat.

Semua alat ada di repo `zkcelestia/claude-code`, branch `claude/loving-goldberg-apqy1r`, folder `video/`:

- `video/explainer/build.py`: generator, spec.json jadi index.html HyperFrames.
- `video/explainer/wtimes.py`: timing per kata (faster-whisper `small`, bahasa `id`).
- `video/explainer/cutout_pose.py`: buang latar pose.
- `video/explainer/patch_band.py`: nambal gelang putih yang ikut kehapus.
- `video/explainer/cutout_pose2.py`: buang latar pose **badan penuh** (sela kaki, bayangan lantai, sela rambut-leher, sela lengan). Pakai ini untuk pose yang kelihatan sampai kaki; pose setengah badan tetap pakai `cutout_pose.py`.
- `video/WORKFLOW.md`: ringkasan.

Contoh proyek lengkap ada di `video/btc`, `video/memecoin`, `video/quantum`, `video/kurs`, dan `video/kurs2`. Masing-masing punya `spec.json`, `SUMBER.md`, `thumb/`, dan `CAPTION.md`.

## Masukan dari bos

- **Naskah PDF**: judul, narasi per bagian, teks layar, catatan produksi, dan daftar "yang TIDAK boleh diklaim". Patuhi daftar itu persis.
- **Pose**: render 3D karakter bos (rambut cokelat jabrik, kaos hitam, gelang putih) dengan latar polos, biasanya tanpa teks. Kasih nama sesuai ekspresinya, misalnya `hp`, `nangis`, `facepalm`, `smug`, `ngamuk`, `lirik`, `ngeledek`, `dadah2`. Pose lama juga bisa dipakai ulang dari proyek lain.
- **Link berita atau postingan** tanpa naskah: Liz yang nulis naskahnya sendiri dari sumber yang udah dibaca.

## Alur kerja

1. **Cek fakta.** Hanya pakai fakta bertanggal dan bersumber yang udah dibaca sendiri, jangan ngarang angka. Fakta yang cuma ada di naskah bos (sumbernya nggak kebuka) tetap boleh dipakai, tapi bilang ke bos dan catat di `SUMBER.md`. Bedakan opini ("gue nggak denger ada yang semarah itu") dari klaim fakta. Jangan menuduh orang atau lembaga tertentu tanpa bukti. Kalau penyebab sesuatu belum dikonfirmasi, tulis "dugaan".
2. **Cutout pose.** Jalankan `python3 video/explainer/cutout_pose.py asli.jpg keluar.png`. Hasilnya lebar 1000 px, latar transparan. Cek hasilnya di lembar kontak. Kalau gelang putih bolong, pakai `python3 video/explainer/patch_band.py asli.jpg keluar.png cx,cy,r`, dengan koordinat di skala lebar 1000.
3. **Narasi.**
   - Panggil `creative_generate_speech` dengan model `eleven_v4`, voice_id `mwOnF2xepZB583o9934h` (ARSYACASSANO).
   - Angka ditulis sebagai kata ("delapan belas ribu delapan ratus").
   - Pakai tag ekspresi seperti `[sarcastic]`, `[deadpan]`, `[laughs]`, `[angry]`, `[sighs]`, `[disappointed]`, `[frustrated]`, `[serious]`.
   - Default 2 take. Jangan pernah memanggil ulang buat retry, karena tiap panggilan makan kredit.
   - Poll `creative_get_flow_run_status`, lalu download `content_url` pakai curl.
   - Kalau kepanjangan, percepat dengan `ffmpeg -af atempo=1.1`. Target 60–90 detik. Kalau naskah bikin durasi jauh lewat target, kasih tahu bos naskahnya perlu dipotong.
4. **Timing kata.** `python3 video/explainer/wtimes.py assets/narasi.mp3 data/whisper.json`. Hasilnya `[{w, s, e}]`.
5. **spec.json.** Lihat bagian di bawah. `narration` per bab harus sama dengan teks yang dibacakan, tapi angkanya ditulis pakai digit (misal "18.800"). Caption diambil dari teks ini, timing dari Whisper (diselaraskan otomatis, jadi salah dengar kecil nggak masalah).
6. **Build.** `python3 video/explainer/build.py <proyek>/spec.json`, lalu di folder proyek jalankan `node <repo>/.claude/skills/hyperframes/scripts/plugin-cli.mjs check`.
7. **Snapshot.** `snapshot --at t1,t2,...`, lalu lihat lembar kontaknya. Cek teks kepotong, kartu numpuk, dan karakter ketutup.
8. **Render.** `render --quality looks -o out_raw.mp4`.
9. **Normalisasi audio.**
   ```bash
   ffmpeg -i out_raw.mp4 -c:v copy -af loudnorm=I=-15:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 out.mp4
   ```
   Ukur pakai `ebur128=peak=true`. Ke bos bilang levelnya **diukur, bukan didengar**.
10. **Kirim dan simpan.** Kirim `out.mp4` ke chat. Tulis `SUMBER.md` (tabel fakta, status, sumber, dan kredit foto). Commit dan push. `out.mp4` masuk .gitignore. Jangan commit rahasia (.env dan sejenisnya).

## spec.json

```json
{
  "audio": "assets/narasi.mp3", "audio_duration": 65.31, "words": "data/whisper.json",
  "handle": "@arsyacassano",
  "poses": {"facepalm": "assets/pose/facepalm.png"},
  "music": {"src": "assets/music.mp3", "duration": 90, "volume": 0.12, "fade_out": 2.0},
  "sfx": [{"kind": "scratch", "at": "frasa", "offset": -0.6, "dur": 1.0}],
  "chapters": [{
    "title": "Judul bab", "label": "Label kartu", "layout": "classic|split|hero",
    "bg": "#c4ddf4", "desk": "#3a78c2", "wipe": "#e5484d", "bg_css": "CSS latar bebas (opsional)",
    "narration": "Teks persis yang dibacakan.",
    "card": [{"type": "stat", "value": "[r]Rp18.400[/r]", "label": "Des 2026", "at": "frasa saat muncul"}],
    "poses": [{"at": "_start", "pose": "lirik"}, {"at": "frasa", "pose": "facepalm", "shake": true}],
    "zoom": [{"at": "frasa punchline", "hold": 1.6}]
  }]
}
```

**Jenis kartu:**
- `heading`, `line`, `small`.
- `strike` (+`strike_at`).
- `row` (label/value), `badge` (color), `stamp`.
- `slam` (size; dibanting masuk, cocok buat hero).
- `paper` (title/sub/org), `chips` (items), `step` (emoji/text/arrow).
- `stat` (value/label, grid 2 kolom).
- `big`, `emoji`, `check` (n/text).
- `dm` (meta/lines; nama pengirim jadi bar hitam).
- `chart` (+`up_at`, atau `"shape": "pump_dump"`).
- `person` (photo/name/role/quote/credit): kartu foto tokoh.
- `search` (query/result/note): mock hasil pencarian polos.

Warna teks: `[g]hijau[/g]`, `[r]merah[/r]`, `[y]kuning[/y]`.

**Layout:**
- `classic`: kartu di atas, karakter di bawah.
- `split`: kartu sempit di kanan (±560 px), karakter di kiri.
- `hero`: tanpa kotak, cuma teks besar.

Ganti-ganti layout antarbab biar bervariasi. Zoom (meja naik) cuma jalan di `classic`. Angka lebar atau kartu `person` jangan ditaruh di `split`.

**Musik dan sfx:**
- `music` bisa berupa list segmen: `{src, start (frasa/angka), offset, stop (frasa), stop_offset, duration, volume, fade_in, fade_out}`. Trik komedi: musik lo-fi berhenti mendadak, efek `scratch`, lalu masuk musik komedi.
- sfx yang tersedia: `pop`, `stamp`, `whoosh`, `scratch`. Simpan di `assets/sfx/*.wav`.
- **SFX pack v2 (sejak Polyester):** `video/polyester/assets/sfx/*.mp3` berisi 10 SFX ElevenLabs: `hit` (judul slam), `swish` (ganti bab), `pop2` (kartu biasa), `tick` (checklist), `levelup` (badge), `scratch2` + `kaching` (gosok kartu lalu menang), `riser` (meter naik), `sting` (pose kaget/shock), `ding` (CTA komentar). Salin foldernya dan pakai pula blok `"sfx_pack"` dari `video/polyester/spec.json` (peran -> `kind`, `ext`, `dur`, `volume`). Jangan generate ulang kalau nggak perlu (~19 kredit per SFX).
- Peran di `sfx_pack`: `slam`, `stamp`, `person`, `pop`, `check`, `badge`, `scratch`, `scratch_win`, `meter`, `meter_fill`, `chapter`, `shake`, `meme`. Entri tambahan (mis. `"cta": {"kind": "ding", ...}`) cuma mendaftarkan file supaya bisa dipanggil lewat override.
- Override per momen: `"sfx": "ding"` (atau `["a","b"]`, atau `"none"` buat bisu) di item kartu, pose, meme, atau bab (untuk suara transisi). Suara yang sama dalam 0,18 detik otomatis dibuang. Hindari dua suara keras di detik yang sama (mis. swish + sting di awal bab): bisukan salah satu.
- **Musik: JANGAN generate di ElevenLabs (hemat kredit).** ElevenLabs cuma buat narasi (suara) dan SFX. Musik pakai ulang dari perpustakaan yang udah ada:
  - `video/memecoin/assets/music_lofi.mp3` (lo-fi santai, 75 dtk)
  - `video/memecoin/assets/music.mp3` (komedi, 96 dtk)
  - `video/quantum/assets/music.mp3` (serius/teknologi, 90 dtk)
  - `video/btc/assets/music.mp3` (upbeat, 75 dtk)
  Kalau kependekan, sambung pakai acrossfade di titik ketukan. Opsi lain: bos upload musik sendiri, atau video dikirim tanpa musik lalu bos tambah lagu dari audio library IG pas posting.

**Meme reaction (wajib, minimal 1 per video):** taruh di bab yang punchline-nya paling kuat.
```json
"meme": [{"at": "frasa", "pose": "facepalm", "top": "GOOGLE SALAH 383 PERAK", "bottom": "RUPIAH: AKU MAH UDAH BIASA", "hold": 1.6}]
```
Bingkai meme (teks Impact putih ber-stroke di atas dan bawah, pose karakter di tengah) muncul di atas kartu, ada guncangan dan sfx `boom` (`assets/sfx/boom.wav`; salin dari `video/kurs2/assets/sfx/`). Opsional: `offset` dan `sfx`. Template memenya selalu karakter bos, jangan pakai gambar meme berhak cipta atau foto orang asli.

**Ilustrasi kejadian (kalau diperlukan):** kartu `{"type": "illus", "src": "assets/illus/nama.jpg", "caption": "teks opsional", "at": "frasa"}`. Ada label "ILUSTRASI" di pojok gambar.
- Gambar dibikin pakai `creative_generate_image`, rasio 4:3 atau 16:9, simpan di `assets/illus/`.
- Gaya konsisten: kartun 3D cerah ala anime, warna senada dengan bab, tanpa teks di gambar.
- Tanpa wajah orang asli yang dikenali, tanpa logo atau merek, dan jangan menggambarkan kejadian yang nggak ada di sumber.
- Maksimal 1–2 per video, taruh di layout `classic`.

**Ritme:** kasih jeda sekitar 0,5 detik setelah punchline. Satu bab kira-kira 8–20 detik. Pose ganti tiap kalimat penting, pakai `shake` buat momen kaget atau kesal.

## Foto tokoh asli

- Ambil hanya foto berlisensi jelas dari Wikimedia Commons, misalnya potret resmi pemerintah RI (PD-IDGov) atau CC BY dengan kredit.
- Tampilkan netral lewat kartu `person` (nama, jabatan, kutipan asli, kredit foto). Jangan diedit buat diledek. Jangan taruh tokoh di thumbnail kalau bisa memberi kesan dia yang disalahkan atas hal yang bukan ucapan atau tindakannya.
- Kutipan harus diatribusikan ke orang yang benar-benar mengucapkannya.
- Kalau API Wikimedia kena rate limit, cari halaman file-nya lewat agen web-fetch, lalu download dari `upload.wikimedia.org`.

## Thumbnail

- Bikin komposisi 1 detik di `<proyek>/thumb/` (isi `index.html`, `hyperframes.json`, `meta.json`, dan `.gitignore` berisi `.hyperframes/`). Contohnya ada di `video/kurs2/thumb`.
- Isinya: judul besar ber-stroke, tag miring, satu kartu angka, pose paling ekspresif, dan handle `@arsyacassano`.
- Ambil gambarnya pakai `snapshot --at 0.5`, simpan jadi `thumbnail.jpg`.
- Semua teks harus di dalam area aman tengah 3:4 (y 240–1680) supaya tetap kebaca di grid profil IG.

## Caption IG

- Hook 1–2 baris, angka kunci, punchline, pertanyaan buat komentar (opsi 1️⃣/2️⃣), lalu baris "Data: …" dan "Opini pribadi, bukan saran keuangan" kalau videonya soal uang.
- Tutup dengan sekitar 10 hashtag termasuk `#arsyacassano`.
- Simpan di `CAPTION.md`.
- Posting ke IG butuh connector (Windsor.ai atau Zapier, IG akun Professional yang terhubung ke FB Page). **Selalu konfirmasi ke bos sebelum posting.**

## Gaya

Komedi sarkas: yang diroast idenya atau kejadiannya, bukan orang anonim. Nama pengirim DM disensor. Nada bisa diganti sesuai permintaan bos (misal versi kecewa), tapi faktanya tetap harus bersumber.

## Gaya v2 (sejak video Polyester, 9 Des 2026)

Tambah `"style": "v2"` dan `"avatar": "assets/avatar.png"` (potongan kepala 160×160 dari salah satu pose) di spec.json.
- Header: progress bar bersegmen per bab (kiri) + badge handle dengan avatar (kanan), judul bab gaya lower-third (kotak nomor warna aksen + panel gelap + garis aksen).
- Warna aksen per bab dari `accent` (default `desk`), juga dipakai buat glow di belakang karakter.
- Caption tanpa kotak: huruf besar putih bergaris hitam, kata aktif kuning dan naik sedikit; posisi top 1380.
- Vignette, kilap di kartu saat muncul, wipe dua lapis.
- Kartu baru: `scratch` (head, value, amount; foil digosok, label REKAP) dan `meter` (label, value, pct, pct_label, left, right).
- Kartu `shot`: foto/screenshot asli dalam bingkai (`src`, `caption`, opsional `foil: true` buat lapisan gosok yang kebuka + SFX gosok/ka-ching, `half: true` buat dua foto berjejer, `w` lebar px). Kalau bos punya bukti asli (screenshot kartu, dashboard), pakai `shot` alih-alih kartu REKAP. Crop ke bagian yang penting biar angkanya kebaca, dan buang info pribadi (nama akun, Discord, email). Lampiran di PDF Muse cuma path file; minta bos kirim fotonya langsung di chat.
- **Ukuran karakter:** pasang `"pose_fit": "auto"` di spec. Generator ngukur kepala tiap pose dari alpha PNG, terus nyamain ukurannya (pose full-body dan setengah badan jadi sama gede), dan karakter di layout hero/split dinaikin. Hasilnya nggak ada ruang kosong dan subtitle jatuh di dada, bukan di muka. Tanpa ini, pose full-body keliatan kecil banget (komplain bos di Polyester).
- Di layout classic, kartu jangan lebih panjang dari sekitar y 1050, biar wajah karakter nggak ketutup. Cek pakai snapshot.
- Latar v2 harus **cerah** (bos nggak suka latar gelap): gradasi dua warna terang per bab + titik putih halus + cahaya lembut, contoh di `video/polyester/spec.json` (`bg_css`). Glow karakter putih, pose dapat bayangan lembut.
- Selalu cek pose di atas latar hijau sebelum render: nggak boleh ada sisa abu-abu di sela kaki, bayangan lantai, atau sela lengan; gelang dan sol putih harus utuh.
- Tanpa `style` tetap gaya lama (v1), jadi video lama aman dirender ulang.
