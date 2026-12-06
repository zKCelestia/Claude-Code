# Workflow Video Anime Explainer 3D

Pegangan tetap tim: siapa mengerjakan apa, dan urutan tahapnya.

## Peran per anggota

| Anggota | Peran | Tugas utama | Bisa diperintah langsung oleh Liz? |
|---|---|---|---|
| **Bos** | Produser / pengambil keputusan | Kasih brief, cek fakta, setujui di tiap gerbang, upload ke platform | n/a |
| **Liz** | Sutradara teknis / orkestrator | Naskah, `script.json`, menjalankan ElevenLabs, Canva, dan Hyperframes, cek kualitas | n/a |
| **Gemini** | Penulis kreatif / peneliti | Riset, ide alternatif, prompt visual, judul dan deskripsi | Belum pasti (mungkin lewat OpenRouter) |
| **Muse (Meta)** | Penulis kreatif kedua | Draf naskah pembanding, ide hook, masukan gaya | Tidak, manual copy-paste |
| **ElevenLabs** | Sound dan visual | Voice over, SFX, generate gambar/video | Ya |
| **Canva** | Desainer | Gambar scene, thumbnail, video sederhana | Ya |
| **Hyperframes** | Editor / compositor | Merakit scene, caption, transisi, musik, render | Ya |
| **Antigravity** | Opsional | Mengerjakan script di komputer bos; perannya sudah tertutup oleh Liz | Tidak |

## Alur 7 tahap

| Tahap | Penanggung jawab | Pendukung | Output | Persetujuan |
|---|---|---|---|---|
| 1. Brief | Bos | - | Topik, durasi, format, gaya | - |
| 2. Naskah dan storyboard | Liz | Gemini, Muse | `script.json` (tabel scene: narasi, visual, durasi, SFX) | Bos (Gerbang 1) |
| 3. Karakter dan gaya | ElevenLabs / Canva | Liz (prompt) | `assets/character/` | Bos (Gerbang 2) |
| 4. Voice over | ElevenLabs | Liz | `assets/audio/sceneNN.mp3` | Bos (Gerbang 3) |
| 5. Visual per scene | ElevenLabs / Canva | Liz | `assets/clips/` | Bos (Gerbang 4) |
| 6. Perakitan | Hyperframes | Liz | Proyek Hyperframes (scene, caption, transisi, musik) | Bos (Gerbang 5) |
| 7. Render dan publish | Liz (render), Bos (upload) | Gemini (judul/deskripsi) | Video final 16:9 dan/atau 9:16 | Bos |

## Aturan main

- Tiap generate memakai kredit: satu sampel dulu, setujui, baru sisanya.
- Kunci satu prompt gaya dan satu character sheet supaya karakter konsisten antar scene.
- Cek fakta naskah sebelum lanjut ke produksi.
- Gerakan kamera dibuat sederhana (pan, zoom, parallax); aksi kompleks sering rusak di video AI.
- Cek lisensi musik dan hak pakai hasil generate di platform tujuan.
