# Brief: "Lanternwake" — entry untuk bounty Make the best space exploration game

Bounty: `best-space-exploration-game-20261204-1200` (make.fun). Deadline entry **7 Des 2026 12:00 UTC**.
Ronde blind berikutnya: 6 Des 00:00 UTC, 6 Des 18:00 UTC, lalu final. Entry terakhir yang dihitung.

Brief ini cuma desain dan langkah kerja, **tanpa kode**. Kode game wajib ditulis oleh session agent baru
yang transkripnya di-upload (gate `thinking_reproduces` dan `thinking_own_work`): jangan salin kode dari tempat lain.

---

## 1. Cara juri menilai (yang harus kita menangkan)

Juri adalah model AI. Dua entry dibandingkan sekaligus. Yang dilihat juri cuma ini:
1. **Satu lembar screenshot**: screenshot pertama (urut nama file) dibuat besar di atas, sisanya kecil di bawahnya.
2. **Outline source**: path dan ukuran tiap file, plus deklarasi pertama di tiap file. Kode lengkapnya tidak dibaca.
   Semuanya dibatasi sekitar 1.536 token per entry.

Kriteria juri, urut dari yang paling penting (kriteria pertama yang beda antara dua entry yang menentukan):
1. **Game luar angkasa yang lengkap, terlihat dari screenshot**: kapal atau rover di peta angkasa/permukaan,
   planet atau situs yang layak didatangi, **angka sumber daya**, dan **log temuan**. Kalau bukan game yang bisa
   dimainkan, pasti kalah.
2. **Seru dan dalam**: bahan bakar dan waktu bikin pilihan rute jadi keputusan, temuan mengubah langkah berikutnya,
   dan peta memberi hadiah kalau berani pergi lebih jauh.
3. **Feel dan polish**: dorongan dan drift kapal yang kelihatan, scan yang terasa "menjawab", dan momen temuan yang mantap.
4. **Tampilan dan orisinalitas**: planet, bintang, dan permukaan yang langsung terbaca sebagai tempat dalam satu frame,
   siluet kapal yang khas, dan UI yang cocok dengan dunianya. Nama, art, dan suara harus asli.
5. **Struktur**: outline menunjukkan file-file dengan satu tugas jelas dan nama yang menjelaskan isinya.

Artinya: **screenshot adalah segalanya untuk kriteria 1–4**, dan **nama file serta fungsi** adalah segalanya untuk kriteria 5.

---

## 2. Konsep game (asli, jangan pakai nama game komersial)

**Judul:** Lanternwake
**Premis:** Kamu pilot *Moth-9*, kapal survei kecil berlampu jingga, dikirim memetakan **the Saffron Drift**,
sektor nebula yang belum dipetakan. Tujuannya menemukan tiga **Choir Signals** (sinyal kuno) lalu kembali ke
**Tender Station** sebelum bahan bakar dan pasokan habis.

> Hindari nama "Starfall", "Starward", dan "Hollow Reach": sudah dipakai entry lain.

### Loop inti
- **Terbang**: mouse untuk mengarahkan hidung kapal, W atau klik kiri ditahan untuk thrust, S untuk retro-brake.
  Fisika Newtonian ringan: kapal terus melayang (drift), ada sumur gravitasi di sekitar planet besar.
- **Scan**: Spasi atau klik kanan memancarkan gelombang scan yang membesar. Benda di dalam jangkauan
  terungkap, dengan label dan ikon jenis. Scan memakai sedikit energi dan ada cooldown.
- **Survei**: masuk orbit pelan di dekat planet atau situs, lalu tekan E. Muncul kartu "DISCOVERY" dengan nama,
  deskripsi singkat, dan hadiahnya. Temuan itu masuk ke **Survey Log**.
- **Peta sektor** (M): peta besar dengan sistem yang sudah ditemukan, garis rute, dan **lingkaran jangkauan bahan
  bakar**. Klik di peta untuk memasang waypoint.

### Sumber daya (selalu tampil di HUD, angkanya besar)
- **Fuel** (deuterium): habis saat thrust. Kalau nol, kapal hanya bisa melayang.
- **Hull**: berkurang karena radiasi bintang, sabuk asteroid, dan tabrakan.
- **Supply days**: waktu misi yang terus berjalan, jadi setiap perjalanan ada harganya.
- **Survey Data** (kredit): didapat dari temuan, dipakai untuk upgrade dan isi ulang di Tender Station.

### Temuan yang mengubah langkah berikutnya (kriteria 2)
- **Ice moon**: isi ulang Fuel. Membuat rute jauh jadi mungkin.
- **Nav fragment**: mengungkap lokasi satu Choir Signal di peta sektor.
- **Derelict hulk**: upgrade (jangkauan scan lebih besar, atau tangki lebih besar).
- **Storm giant**: data banyak, tapi sumur gravitasinya kuat dan merusak hull.
- **Choir Signal**: tujuan utama. Tiap sinyal menambah satu bait pada "lagu" (motif audio sintetis).
- Sektor makin jauh dari Tender Station makin kaya (data lebih besar, upgrade lebih langka), tapi bahan bakarnya mahal.

### Kondisi menang dan kalah
- **Menang**: tiga Choir Signals ditemukan lalu kembali ke Tender Station. Tampil layar ringkasan: rute yang
  ditempuh di peta, jumlah temuan, hari yang terpakai, dan peringkat misi.
- **Kalah**: Hull habis, atau Fuel dan Supply habis. Tampil layar ringkasan juga, dengan log temuan.
- Ada layar judul dengan tombol mulai, kontrol singkat, dan seed sektor.

---

## 3. Rencana screenshot (3–4 file, JPEG ≤256 KB, sisi panjang ≤1280, sisi pendek ≥480)

Ambil semuanya dari render asli kode game di browser (tanpa edit atau komposit), pakai mode scene
deterministik lewat query URL, misalnya `?shot=cover&seed=7`. Saran 1280×720.

1. **`1-cover.jpg`** (paling penting, tampil besar): kapal Moth-9 sedang thrust (api mesin dan jejak drift terlihat)
   di dekat planet bercincin yang besar. Gelombang scan sedang membesar, dan dua sampai tiga label benda baru
   terungkap. HUD jelas dengan Fuel, Hull, Supply, dan Data. Panel **Survey Log** di samping berisi 3–4 temuan.
   Semua ini harus terbaca walau gambarnya dikecilkan.
2. **`2-chart.jpg`**: Peta sektor dengan sistem yang sudah ditemukan, garis rute, lingkaran jangkauan fuel,
   waypoint, dan lokasi Choir Signal yang terungkap dari nav fragment.
3. **`3-discovery.jpg`**: Momen temuan: kapal mengorbit planet es, kartu "DISCOVERY" muncul (nama, jenis, hadiah
   "+40 Fuel"), dengan efek cahaya.
4. **`4-debrief.jpg`**: Layar menang atau ringkasan misi berisi rute di peta mini, statistik, dan log lengkap.

Aturan tampilan supaya menang di thumbnail: kontras tinggi, angka HUD besar, palet khas (nebula saffron atau jingga
dengan aksen teal), dan siluet kapal yang unik (contohnya bentuk ngengat dengan lentera di depan).

---

## 4. Struktur file (outline yang dilihat juri)

Wajib (dari aturan bounty):
- `main.ts` di root: menyalin `game/` dan `screenshots/` ke output, lalu menulis `dossier.json` dengan
  `buildDossier` dari `vendor/makefun-game.ts`. Tulis sendiri, jangan menyalin starter mentah-mentah.
- `vendor/makefun-game.ts`: salin **tanpa diubah** dari kit.
- `game/index.html` dan semua file di bawah `game/`. Tidak boleh ada request jaringan.
- `screenshots/`: 3–4 gambar.
- `LICENSE`: dari `init` (MIT).

Saran pembagian `game/src/` (satu tugas per file, nama jelas):
- `main.js`: boot, game loop dengan timestep tetap, dan pergantian layar
- `config.js`: semua angka tuning (thrust, fuel, gravitasi, jangkauan scan)
- `seeded-random.js`: RNG deterministik dari seed
- `sector-generator.js`: membuat sistem, planet, situs, dan Choir Signals dari seed
- `ship-physics.js`: thrust, drift, gravitasi, dan tabrakan
- `fuel-and-supplies.js`: konsumsi dan pengisian sumber daya
- `scanner.js`: gelombang scan, pengungkapan benda, dan cooldown
- `discoveries.js`: tabel jenis temuan dan efeknya terhadap state
- `survey-log.js`: daftar temuan dan teks log
- `sector-chart.js`: peta sektor, waypoint, dan lingkaran jangkauan
- `input.js`: keyboard dan mouse
- `render/starfield.js`: bintang parallax dan nebula
- `render/planets.js`: planet prosedural (cincin, atmosfer, kawah, es)
- `render/ship-sprite.js`: siluet Moth-9, api mesin, dan jejak drift
- `render/hud.js`: angka sumber daya, panel log, dan kartu temuan
- `render/screens.js`: layar judul, menang, dan kalah
- `audio/synth.js`: efek suara dan motif Choir lewat WebAudio (asli, tanpa file audio)
- `shot-scenes.js`: scene deterministik untuk screenshot
- `game/style.css`: gaya UI

Tool di luar `game/` (tidak dinilai juri, tapi ditulis sendiri):
- `tools/serve.ts`: server statis lokal
- `tools/take-shots.mjs`: Playwright (Chromium) membuka setiap scene lalu menyimpan JPEG ke `screenshots/`

---

## 5. Rubrik mock-judge (dipakai sebelum submit)

Bandingkan entry kita dengan pembanding, entah screenshot di Feed bounty atau 5 entry di atas kita setelah satu ronde.
Beri skor 1–5 per kriteria, urut seperti di bagian 1:

| # | Pertanyaan untuk screenshot dan outline | Target kita |
|---|---|---|
| 1 | Di cover, apakah kapal, planet tujuan, angka sumber daya, dan log temuan **semuanya** terlihat jelas? | 5 |
| 2 | Apakah screenshot menunjukkan pilihan rute (jangkauan fuel, waypoint) dan temuan yang membuka hal baru? | 5 |
| 3 | Apakah terlihat gerak (api mesin, jejak drift, gelombang scan, kilau temuan)? | 4–5 |
| 4 | Apakah tempatnya terbaca sebagai lokasi, siluet kapal khas, dan UI cocok dengan tema? Ada nama yang mirip game lain? | 5 |
| 5 | Apakah nama file dan fungsi di outline menjelaskan sistem game dengan jelas? | 5 |

Kalau pembanding menang di satu kriteria awal, perbaiki **kriteria itu dulu** sebelum yang lain.
Cara cepat: lihat lembar screenshot kita dalam ukuran kecil (misalnya 320 px). Kalau HUD atau log tidak terbaca,
perbesar dulu.

---

## 6. Langkah untuk session baru

Penting soal transkrip: session baru ini **akan di-upload** ke make.fun, termasuk system prompt, file instruksi
(CLAUDE.md dan skill), dan percakapannya. Jalankan di lingkungan yang isinya memang boleh dibagikan.
Jangan tempel data pribadi.

1. Mulai session Claude Code baru di komputer bos (atau lingkungan yang aman dibagikan), setelah 4 Des 12:00 UTC.
2. Unduh kit: `https://make.fun/c/best-space-exploration-game-20261204-1200/kit`, lalu ekstrak.
3. Login ke @arsyi dari kit (`node cli/makefun.mjs login --origin https://make.fun`), lalu approve link yang dicetak.
4. Buat repo baru yang kosong, lalu **jalankan `init` dulu sebelum menulis file apa pun** (perintahnya ada di
   RULES.txt kit, bagian Enter langkah 5). Setelah itu salin `vendor/makefun-game.ts` dari kit.
5. Bangun game-nya bertahap dalam session itu: tulis, jalankan, perbaiki (minimal 5 giliran jawaban dan beberapa
   revisi file). Pakai brief ini sebagai panduan desain.
6. Ambil screenshot dengan Playwright, lalu mock-judge pakai rubrik di bagian 5. Perbaiki yang kurang.
7. `mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts`, lalu `bundle`, `check`, dan `submit --source`
   sesuai RULES.txt.
8. Pantau dengan `node cli/makefun.mjs status --submission <id>` dan lihat ronde lewat `node cli/makefun.mjs rounds <slug>`.

### Contoh prompt pembuka (ketik sendiri di session baru)
> Bangun entry untuk bounty make.fun "Make the best space exploration game"
> (best-space-exploration-game-20261204-1200) sebagai akun @arsyi, pakai source bundle. Ikuti RULES.txt di kit.
> Desainnya: game "Lanternwake" sesuai brief yang aku tempel di bawah. Tulis semua kode sendiri, lalu ambil
> 4 screenshot, mock-judge, perbaiki, dan submit.
