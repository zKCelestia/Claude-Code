#!/usr/bin/env python3
"""Rakit video POV dari klip + audio per scene, sesuai proyek.json.

Pemakaian:
    python3 video/tools/rakit.py video/barista/proyek.json --cek
    python3 video/tools/rakit.py video/barista/proyek.json            # render final
    python3 video/tools/rakit.py video/barista/proyek.json --animatik # boleh ada aset kosong

Aturan:
- Scene "dialog": "audio" berisi 2 file [customer, arsya] (disarankan; hening di
  tepi tiap file dibuang, lalu disisipkan jeda pasti), atau 1 file berisi
  Customer lalu Arsya. Untuk 1 file, jeda di antara
  keduanya dicari otomatis (silencedetect) lalu diganti jeda pasti
  (`jeda_skakmat`, default 0,5 dtk). Bisa dipaksa dengan "potong": [mulai, selesai].
  Shot pertama tampil selama bagian customer + jeda, shot kedua selama skakmat.
- Scene "tunggal": satu shot, satu audio.
- "tahan": detik diam tambahan di akhir scene (gambar tetap jalan).
- Klip lebih pendek dari durasi: frame terakhir ditahan. Isi "klip" boleh
  berupa daftar; klip-klip itu disambung berurutan.
- Mode --animatik: klip yang belum ada diganti kartu warna berlabel, audio yang
  belum ada diganti hening sepanjang "perkiraan_detik". Buat cek tempo dan teks.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

FONT_CADANGAN = [
    "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
SR = 48000


def jalankan(cmd: list[str]) -> str:
    hasil = subprocess.run(cmd, capture_output=True, text=True)
    if hasil.returncode != 0:
        sys.exit(f"ffmpeg gagal:\n{' '.join(cmd)}\n\n{hasil.stderr[-3000:]}")
    return hasil.stderr


def durasi(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def cari_jeda(audio: Path, ambang_db: int, min_dtk: float) -> tuple[float, float] | None:
    """Jeda hening terpanjang di bagian tengah audio (antara customer dan Arsya)."""
    log = jalankan(["ffmpeg", "-hide_banner", "-i", str(audio), "-af",
                    f"silencedetect=noise={ambang_db}dB:d={min_dtk}", "-f", "null", "-"])
    mulai = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    selesai = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    total = durasi(audio)
    kandidat = [(s, e) for s, e in zip(mulai, selesai)
                if s > 0.3 and e < total - 0.3]
    if not kandidat:
        return None
    return max(kandidat, key=lambda se: se[1] - se[0])


def tulis_teks(folder: Path, nama: str, teks: str, lebar: int) -> Path:
    path = folder / f"{nama}.txt"
    path.write_text("\n".join(textwrap.wrap(teks.upper(), lebar)), encoding="utf-8")
    return path


def esc(path: Path) -> str:
    return str(path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


class Perakit:
    def __init__(self, proyek_path: Path, animatik: bool):
        self.dir = proyek_path.parent
        self.p = json.loads(proyek_path.read_text(encoding="utf-8"))
        self.animatik = animatik
        self.W, self.H = self.p.get("ukuran", [1080, 1920])
        self.fps = self.p.get("fps", 30)
        self.jeda = self.p.get("jeda_skakmat", 0.5)
        font = self.p.get("font")
        kandidat = ([font] if font else []) + FONT_CADANGAN
        self.font = next((f for f in kandidat if Path(f).exists()), None)
        if not self.font:
            sys.exit("Font tidak ketemu. Isi 'font' di proyek.json.")
        self.dir_klip = self.dir / self.p.get("folder_klip", "aset/klip")
        self.dir_audio = self.dir / self.p.get("folder_audio", "aset/audio")
        self.tmp = Path(tempfile.mkdtemp(prefix="rakit-"))

    # ---------- pengecekan ----------
    def daftar_klip(self, shot: dict) -> list[str]:
        k = shot["klip"]
        return k if isinstance(k, list) else [k]

    def daftar_audio(self, sc: dict) -> list[Path]:
        a = sc["audio"]
        return [self.dir_audio / x for x in (a if isinstance(a, list) else [a])]

    def cek(self) -> list[str]:
        hilang = []
        for sc in self.p["scene"]:
            for au in self.daftar_audio(sc):
                if not au.exists():
                    hilang.append(f"audio  {au.name}  (scene {sc['id']})")
            for shot in sc["shot"]:
                for k in self.daftar_klip(shot):
                    if not (self.dir_klip / k).exists():
                        hilang.append(f"klip   {k}  (scene {sc['id']})")
        return hilang

    # ---------- audio ----------
    def siapkan_audio(self, sc: dict) -> tuple[Path, list[float]]:
        """Kembalikan wav scene dan durasi tiap shot."""
        daftar = self.daftar_audio(sc)
        sumber = daftar[0]
        keluar = self.tmp / f"{sc['id']}.wav"
        tahan = sc.get("tahan", 0.0)
        tipe = sc.get("tipe", "dialog")
        kira = sc.get("perkiraan_detik")

        if not all(au.exists() for au in daftar):
            if not self.animatik:
                sys.exit(f"Audio hilang: {', '.join(str(au) for au in daftar if not au.exists())}")
            bagian = kira if isinstance(kira, list) else [kira or 5]
            if tipe == "dialog":
                durs = [bagian[0] + self.jeda, bagian[1] + tahan]
            else:
                durs = [bagian[0] + tahan]
            jalankan(["ffmpeg", "-y", "-f", "lavfi", "-i",
                      f"anullsrc=r={SR}:cl=mono", "-t", f"{sum(durs):.3f}", str(keluar)])
            return keluar, durs

        if tipe == "tunggal":
            jalankan(["ffmpeg", "-y", "-i", str(sumber), "-af",
                      f"aresample={SR},apad=pad_dur={tahan}", "-ac", "1", str(keluar)])
            return keluar, [durasi(keluar)]

        if len(daftar) == 2:
            # customer & Arsya file terpisah: buang hening tepi, sisipkan jeda pasti
            rapi = ("aresample={sr},silenceremove=start_periods=1:start_threshold=-45dB,"
                    "areverse,silenceremove=start_periods=1:start_threshold=-45dB,"
                    "areverse,asetpts=PTS-STARTPTS").format(sr=SR)
            bagian1 = self.tmp / f"{sc['id']}_c.wav"
            jalankan(["ffmpeg", "-y", "-i", str(daftar[0]), "-af", rapi, "-ac", "1",
                      str(bagian1)])
            fc = (f"[0:a]{rapi}[a1];[1:a]{rapi},apad=pad_dur={tahan}[a2];"
                  f"aevalsrc=0:d={self.jeda}:s={SR}[j];[a1][j][a2]concat=n=3:v=0:a=1[a]")
            jalankan(["ffmpeg", "-y", "-i", str(daftar[0]), "-i", str(daftar[1]),
                      "-filter_complex", fc, "-map", "[a]", "-ac", "1", str(keluar)])
            dur_a = durasi(bagian1) + self.jeda
            return keluar, [dur_a, durasi(keluar) - dur_a]

        potong = sc.get("potong") or cari_jeda(
            sumber, self.p.get("ambang_hening_db", -35), self.p.get("min_hening", 0.15))
        if not potong:
            sys.exit(f"Scene {sc['id']}: jeda customer→Arsya tidak ketemu. "
                     f"Isi \"potong\": [mulai, selesai] di proyek.json.")
        s, e = potong
        fc = (f"[0:a]aresample={SR},atrim=0:{s},asetpts=PTS-STARTPTS[a1];"
              f"[0:a]aresample={SR},atrim=start={e},asetpts=PTS-STARTPTS,"
              f"apad=pad_dur={tahan}[a2];"
              f"aevalsrc=0:d={self.jeda}:s={SR}[j];"
              f"[a1][j][a2]concat=n=3:v=0:a=1[a]")
        jalankan(["ffmpeg", "-y", "-i", str(sumber), "-filter_complex", fc,
                  "-map", "[a]", "-ac", "1", str(keluar)])
        total = durasi(keluar)
        dur_a = s + self.jeda
        return keluar, [dur_a, total - dur_a]

    # ---------- video ----------
    def filter_teks(self, shot: dict, nama: str) -> str:
        if not shot.get("teks"):
            return ""
        f = tulis_teks(self.tmp, nama, shot["teks"], self.p.get("teks_per_baris", 16))
        y = "h*0.13" if shot.get("posisi_teks") == "atas" else "h*0.70"
        ukuran = self.p.get("ukuran_teks", 78)
        return (f",drawtext=fontfile='{esc(Path(self.font))}':textfile='{esc(f)}'"
                f":fontsize={ukuran}:fontcolor=white:borderw=7:bordercolor=black"
                f":line_spacing=14:text_align=center:x=(w-text_w)/2:y={y}"
                f":alpha='min(1,t/0.15)'")

    def render_scene(self, sc: dict) -> Path:
        wav, durs = self.siapkan_audio(sc)
        if len(durs) != len(sc["shot"]):
            sys.exit(f"Scene {sc['id']}: jumlah shot ({len(sc['shot'])}) "
                     f"tidak cocok dengan tipe '{sc.get('tipe', 'dialog')}'.")
        inputs: list[str] = []
        fc: list[str] = []
        label_v = []
        idx = 0
        for n, (shot, d) in enumerate(zip(sc["shot"], durs)):
            klip = [self.dir_klip / k for k in self.daftar_klip(shot)]
            norm = (f"scale={self.W}:{self.H}:force_original_aspect_ratio=increase,"
                    f"crop={self.W}:{self.H},fps={self.fps},setsar=1,format=yuv420p")
            if all(k.exists() for k in klip):
                bagian = []
                for k in klip:
                    inputs += ["-i", str(k)]
                    fc.append(f"[{idx}:v]{norm},setpts=PTS-STARTPTS[s{n}_{idx}]")
                    bagian.append(f"[s{n}_{idx}]")
                    idx += 1
                gabung = (f"{''.join(bagian)}concat=n={len(bagian)}:v=1:a=0,"
                          if len(bagian) > 1 else f"{bagian[0]}null,")
                fc.append(f"{gabung}tpad=stop_mode=clone:stop_duration={d:.3f},"
                          f"trim=duration={d:.3f},setpts=PTS-STARTPTS"
                          f"{self.filter_teks(shot, f'{sc['id']}_{n}')}[v{n}]")
            else:
                if not self.animatik:
                    sys.exit(f"Klip hilang: {', '.join(str(k) for k in klip if not k.exists())}")
                warna = ["0x4a3428", "0x2f4a5a"][n % 2]
                inputs += ["-f", "lavfi", "-i",
                           f"color=c={warna}:s={self.W}x{self.H}:r={self.fps}:d={d:.3f}"]
                lab = tulis_teks(self.tmp, f"lab_{sc['id']}_{n}",
                                 f"[{sc['id']}] {shot.get('label', '')}", 26)
                fc.append(f"[{idx}:v]format=yuv420p,drawtext=fontfile='{esc(Path(self.font))}'"
                          f":textfile='{esc(lab)}':fontsize=44:fontcolor=white@0.85"
                          f":line_spacing=10:text_align=center:x=(w-text_w)/2:y=h*0.40"
                          f"{self.filter_teks(shot, f'{sc['id']}_{n}')}[v{n}]")
                idx += 1
            label_v.append(f"[v{n}]")
        inputs += ["-i", str(wav)]
        fc.append(f"{''.join(label_v)}concat=n={len(label_v)}:v=1:a=0[v]")
        keluar = self.tmp / f"scene_{sc['id']}.mp4"
        jalankan(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc),
                  "-map", "[v]", "-map", f"{idx}:a", *self.enc(), str(keluar)])
        return keluar

    def enc(self) -> list[str]:
        return ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(self.fps),
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "1"]

    def hitam(self, d: float, nama: str) -> Path:
        keluar = self.tmp / f"{nama}.mp4"
        jalankan(["ffmpeg", "-y", "-f", "lavfi", "-i",
                  f"color=c=black:s={self.W}x{self.H}:r={self.fps}:d={d}",
                  "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", str(d),
                  *self.enc(), str(keluar)])
        return keluar

    # ---------- final ----------
    def render(self, output: Path) -> None:
        potongan = []
        gap = self.p.get("jeda_hitam", 0.3)
        for i, sc in enumerate(self.p["scene"]):
            print(f"  scene {sc['id']} {sc.get('nama', '')}")
            if i > 0 and gap > 0:
                potongan.append(self.hitam(gap, f"hitam_{i}"))
            potongan.append(self.render_scene(sc))
        if self.p.get("hitam_akhir", 0) > 0:
            potongan.append(self.hitam(self.p["hitam_akhir"], "hitam_akhir"))

        daftar = self.tmp / "daftar.txt"
        daftar.write_text("".join(f"file '{p}'\n" for p in potongan))
        mentah = self.tmp / "mentah.mp4"
        jalankan(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(daftar),
                  "-c", "copy", str(mentah)])

        amb = self.p.get("ambience") or {}
        amb_file = self.dir / amb["file"] if amb.get("file") else None
        output.parent.mkdir(parents=True, exist_ok=True)
        if amb_file and amb_file.exists():
            fc = (f"[1:a]aresample={SR},volume={amb.get('volume', 0.12)}[b];"
                  f"[0:a][b]amix=inputs=2:duration=first:normalize=0,"
                  f"loudnorm=I=-14:TP=-1.5:LRA=11[a]")
            jalankan(["ffmpeg", "-y", "-i", str(mentah), "-stream_loop", "-1",
                      "-i", str(amb_file), "-filter_complex", fc, "-map", "0:v",
                      "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                      "-movflags", "+faststart", str(output)])
        else:
            if amb_file:
                print(f"  (ambience {amb_file.name} belum ada, dilewati)")
            jalankan(["ffmpeg", "-y", "-i", str(mentah), "-af",
                      "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac",
                      "-b:a", "192k", "-movflags", "+faststart", str(output)])
        print(f"Selesai: {output}  ({durasi(output):.1f} detik)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proyek", type=Path)
    ap.add_argument("--cek", action="store_true", help="cuma cek aset yang belum ada")
    ap.add_argument("--animatik", action="store_true",
                    help="render walau aset belum lengkap (kartu placeholder)")
    ap.add_argument("-o", "--output", type=Path)
    a = ap.parse_args()

    r = Perakit(a.proyek, a.animatik)
    hilang = r.cek()
    if a.cek:
        print("Aset lengkap." if not hilang else
              f"Belum ada {len(hilang)} aset:\n  " + "\n  ".join(hilang))
        return
    if hilang and not a.animatik:
        sys.exit(f"Belum ada {len(hilang)} aset (jalankan --cek). "
                 f"Pakai --animatik buat preview.")
    nama = r.p.get("output", "output/video.mp4")
    if a.animatik:
        nama = nama.replace(".mp4", "-animatik.mp4")
    out = a.output or (r.dir / nama)
    try:
        r.render(out)
    finally:
        shutil.rmtree(r.tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
