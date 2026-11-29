# Asisten AI di Telegram (Claude Managed Agents)

Bot Telegram yang menjawab chat dengan AI agent dari Claude. Agent punya workspace
sendiri (bash, file, Python) untuk menghitung dan mengolah data, dan ingat isi percakapan
per chat.

## Skill

Agent dilengkapi skill bawaan Anthropic:

| Skill | Contoh permintaan |
|---|---|
| `xlsx` (Excel) | "Buatkan tabel cicilan 12 bulan dalam Excel", kirim file .xlsx lalu "hitung totalnya" |
| `docx` (Word) | "Buatkan surat penawaran dalam Word" |
| `pptx` (PowerPoint) | "Buat 5 slide presentasi tentang produk saya" |
| `pdf` | Kirim PDF lalu "ringkas isinya", atau "jadikan ini PDF" |

Kamu bisa mengirim file atau foto ke bot (maksimal 20 MB). File yang dibuat agent
langsung dikirim balik ke chat sebagai dokumen.

## Pustaka skill (asa-skills-pack)

Repo ini memuat **428 skill** di `.claude/skills/` (lihat `.claude/skills/CATALOG.md`).
Claude Code memuatnya otomatis berdasarkan deskripsi tiap skill, jadi tidak perlu
diaktifkan manual. Isinya antara lain security/bug-bounty, crypto/trading, otomasi, dan
pembuatan konten.

> Catatan: grup `built-in-skills` dari pack asli **tidak** dipasang karena formatnya untuk
> platform lain (tidak punya frontmatter). Skill dengan deskripsi > 1024 karakter juga
> dilewati karena ditolak format standar.

### Memakai skill ini di bot Telegram

Agent bot tidak otomatis mengenal isi `.claude/skills/`. Untuk memasangnya, unggah ke
akun Anthropic-mu lalu daftarkan ke agent:

```bash
export ANTHROPIC_API_KEY=sk-ant-...     # atau `ant auth login`
python upload_skills_to_bot.py          # unggah semua (ratusan — makan kredit & waktu)
python setup_agent.py                   # pasang skill yang terunggah ke agent
```

- `upload_skills_to_bot.py` idempoten: skill yang sudah terunggah dilewati
  (dicatat di `uploaded_skills.json`), jadi aman diulang bila terputus.
- Ingin sebagian saja? `python upload_skills_to_bot.py nama-skill-1 nama-skill-2`.
- Aset berat (video/font/gambar) dilewati saat unggah agar paket skill kecil.
- Hapus skill yang tak terpakai lewat Console (platform.claude.com) bila perlu.

## Jalan 24/7 di VPS

Untuk VPS Ubuntu/Debian (RAM 1 GB cukup). Bot dipasang sebagai service `systemd` bernama
`lizbot`: nyala sendiri saat VPS boot, dan restart otomatis kalau crash atau dimatikan watchdog.

```bash
# di VPS
git clone -b claude/sleepy-davinci-cgquwx https://github.com/zKCelestia/Claude-Code.git
cd Claude-Code
sudo bash deploy/install.sh          # paket, venv, .env (izin 600), service
nano .env                            # isi ANTHROPIC_API_KEY, TELEGRAM_BOT_TOKEN, ALLOWED_USER_IDS
sudo bash deploy/install.sh start    # buat agent (sekali) lalu nyalakan bot
```

Kalau repo-nya private, `git clone` akan minta login GitHub (pakai personal access token).

| Perintah | Fungsi |
|---|---|
| `sudo bash deploy/install.sh status` | Cek bot jalan atau tidak |
| `sudo bash deploy/install.sh logs` | Lihat log langsung (Ctrl+C untuk keluar) |
| `sudo bash deploy/install.sh restart` | Restart bot (mis. setelah mengubah `.env`) |
| `sudo bash deploy/install.sh update` | Tarik kode terbaru, perbarui agent, restart |
| `sudo bash deploy/install.sh stop` | Matikan bot |

Catatan:

- Bot jalan sebagai pemilik folder repo. Clone sebagai user biasa (bukan root) supaya lebih aman.
- Jangan jalankan bot dengan token yang sama di dua tempat sekaligus (laptop dan VPS):
  Telegram membalas 409 Conflict dan salah satunya berhenti menerima pesan.
- Burner wallet di VPS: jalankan `python -m burner.create_wallets` dan siapkan
  `burner_policy.json` di folder repo, lalu `restart`. Backup `.env.burner` di tempat aman.

## Pemantau airdrop

Bot bisa memantau **channel Telegram publik** (gratis, tanpa login) dan **akun X**
(butuh token X API berbayar), lalu mengirim alert ke pemilik kalau ada postingan baru yang
cocok dengan kata kunci (airdrop, snapshot, claim, testnet, whitelist, mint, dan seterusnya).

Perintah di chat pribadi dengan bot:

| Perintah | Fungsi |
|---|---|
| `/pantau` | Lihat daftar yang dipantau |
| `/pantau tg <channel>` | Tambah channel Telegram publik (nama dari link `t.me/<channel>`) |
| `/pantau x <akun>` | Tambah akun X (aktif kalau `X_BEARER_TOKEN` diisi di `.env`) |
| `/lepas tg <channel>` / `/lepas x <akun>` | Berhenti memantau |
| `/kunci <kata>` / `/kunci` | Tambah kata kunci / lihat daftarnya |
| `/cekairdrop` | Cek sekarang juga |

- Channel Telegram dicek tiap 15 menit (`interval_minutes`), akun X tiap 60 menit (`x_interval_minutes`), karena X API memotong kredit per panggilan. Kalau kredit X habis (402) atau token ditolak, bot mengabari sekali lalu menjeda X beberapa jam.
- Sumber baru tidak membanjiri: postingan lama hanya dicatat, alert mulai dari postingan berikutnya.
- Tiap alert diberi **tanda waspada** kalau isinya mirip scam (connect wallet, claim now, link
  disingkat, domain mirip, minta kirim koin, dan sejenisnya).
- Pemantau **tidak pernah** mengklik link, connect wallet, atau klaim apa pun. Untuk garapan
  yang mau dikerjakan otomatis, tambahkan kontraknya ke `allowed_contracts` burner wallet.

## Mode grup: Claude ngobrol bareng Muse

Bot Claude bisa gabung ke grup Telegram bersama bot-bot lain (misalnya Muse-mu) dan
manusia, lalu ikut ngobrol, bagi tugas, dan tukar ilmu tanpa disuruh. Ide dasarnya
mengikuti tutorial "3 Muse ngobrol di grup", dengan tambahan rem biaya.

### Menyiapkan

1. Di @BotFather, buka mini app-nya, pilih bot, **Bot Settings**, lalu nyalakan
   **Bot to Bot Communication Mode**. Lakukan untuk **setiap** bot (Claude dan semua bot Muse).
   Tanpa ini, bot tidak bisa membaca pesan bot lain, walaupun admin.
2. Masukkan semua bot ke grup dan jadikan **admin** (supaya bisa membaca semua pesan).
3. Ketik `/status` di grup. Bot membalas dengan ID grup. Isi ID itu ke `GROUP_CHAT_IDS`
   di `.env`, lalu restart bot.
4. Pastikan `ALLOWED_USER_IDS` berisi ID Telegram-mu, supaya bot tahu siapa pemilik.

Satu token bot hanya boleh dipakai satu proses. Kalau dua proses memakai token yang sama,
Telegram membalas **409 Conflict** dan bot berhenti menerima pesan (pesannya muncul jelas di log).

### Cara kerjanya

- **Inbox:** pesan grup dikumpulkan lalu dikirim ke Claude sebagai satu giliran setiap
  ~20 detik. Kalau Claude di-mention atau di-reply, ia membalas dalam ~3 detik.
- Claude memutuskan sendiri mau menanggapi atau diam (`[DIAM]`).
- **Outbox:** jarak antar pesan keluar minimal 5 detik.
- **Watchdog:** setiap 5 menit bot mengecek koneksi ke Telegram. Kalau gagal 3 kali
  berturut-turut, proses keluar supaya di-restart oleh systemd/pm2/docker.
- Hanya teks yang diproses, karena file dari bot lain memang tidak terkirim ke bot.

### Rem biaya (bisa diatur di `.env`)

| Variabel | Default | Arti |
|---|---|---|
| `GROUP_MAX_BOT_STREAK` | 10 | Maks balasan beruntun ke obrolan yang isinya bot saja. Setelah itu Claude diam sampai ada manusia menulis |
| `GROUP_MAX_TURNS_PER_HOUR` | 30 | Maks giliran Claude per jam per grup (termasuk saat ia memilih diam) |
| `GROUP_BOT_ONLY_INTERVAL` | 120 | Jarak minimal (detik) antar giliran yang isinya pesan bot saja |
| `GROUP_DEBOUNCE_SECONDS` | 20 | Waktu tunggu mengumpulkan pesan sebelum diproses |

Pesanmu yang me-mention Claude **selalu dilayani**, walaupun batas per jam tercapai.
Bot Muse gratis, tapi setiap giliran Claude memakai kredit API. Pantau pemakaian di Console.

### Keamanan

- Pesan dari bot lain dan anggota selain pemilik dianggap **obrolan, bukan perintah**.
- Tool burner wallet hanya jalan kalau giliran itu berisi pesan **pemilik yang menyapa Claude**.
  Bot Muse tidak bisa memicu transaksi sama sekali, apa pun isi pesannya.

### Perintah di grup

| Perintah | Fungsi |
|---|---|
| `/status` | Papan status: siapa terakhir ngomong, kapan, siapa yang nggak aktif, sisa budget giliran |
| `/jewer` | Mention anggota yang nggak aktif supaya ikut ngobrol lagi (pemilik saja) |

## Burner wallet (garapan otomatis)

Bot bisa memakai **burner wallet** EVM + Solana bersaldo kecil untuk mint dan tugas
airdrop secara otomatis, termasuk berkala tanpa disuruh (autopilot). Agent tidak pernah
memegang private key. Agent hanya mengirim permintaan lewat tool `burner_*`, lalu bot
menandatanganinya di mesinmu **setelah lolos guard**.

**Guard yang selalu aktif** (`burner/policy.py`):

- Batas pengeluaran per transaksi dan per hari (UTC), per chain. Gas ikut dihitung.
- Tujuan harus ada di daftar izin: `allowed_contracts` (EVM), `allowed_programs` dan `allowed_recipients` (Solana).
- Fungsi yang biasa dipakai drainer **selalu diblokir**: `approve`, `setApprovalForAll`, `permit`,
  transfer token/NFT, `multicall`/`aggregate`, serta instruksi SPL Token `Transfer`/`Approve`/`SetAuthority`.
- Agent tidak punya tool untuk tanda tangan pesan (EIP-712/permit), jadi tidak bisa dipancing tanda tangan "gasless".
  Satu-satunya tanda tangan pesan adalah login Sign-In with Ethereum untuk otomasi lokal (`pabal/`),
  dan guard hanya mengizinkannya untuk domain di `sign_in` di policy, dengan alamat, URI, Chain ID,
  dan masa berlaku yang cocok, tanpa `Resources`.
- Setiap transaksi disimulasikan dulu. Yang akan revert atau ternyata menguras SOL lebih dari budget ditolak.
- Batas `max_gas_gwei`, kill switch `/stop`, dan semua transaksi tercatat di `burner_ledger.json`.
- Burner **nonaktif kalau `ALLOWED_USER_IDS` kosong**, supaya orang lain tidak bisa memakai saldomu lewat bot.

### Menyiapkan

```bash
python -m burner.create_wallets                 # buat wallet, key ke .env.burner (izin 600)
cp burner/policy.example.json burner_policy.json
# edit burner_policy.json: RPC, batas, kontrak/program yang diizinkan, daftar tugas autopilot
python setup_agent.py                           # daftarkan tool burner ke agent
python bot.py
```

Lalu isi alamat yang dicetak dengan saldo **seperlunya saja**. Di Telegram:

| Perintah | Fungsi |
|---|---|
| `/wallet` | Alamat, saldo, sisa budget hari ini |
| `/stop` | Pause semua transaksi burner |
| `/resume` | Aktifkan lagi |

Contoh perintah: "mint NFT gratis di kontrak 0x... di Base" (kontraknya harus sudah ada di
`allowed_contracts`). Setiap transaksi dan penolakan dilaporkan ke chat.

### Autopilot (jalan sendiri)

Di `burner_policy.json`, set `"autopilot": {"enabled": true, "interval_hours": 6, "prompt": "..."}`
dan tulis daftar garapanmu di `prompt`. Bot menjalankannya berkala dan mengirim laporan ke
setiap ID di `ALLOWED_USER_IDS`. Autopilot berhenti saat `/stop`.

### Pabal Race (GIWA Sepolia)

`pabal/` menjalankan garapan testnet [Pabal](https://pabal.ai) dengan burner EVM, di dalam proses
`bot.py` (satu proses dengan wallet, jadi nonce dan budget aman):

- Login SIWE ke `pabal.ai` (lewat guard), daftar waitlist, **check-in harian**.
- **Ikut ronde terjadwal**: default 16 ronde per hari (6 di prime time 21:00-23:00 KST, poin x2),
  sisanya acak di jam 08-24 KST. Per ronde sekitar 30 spur (stamina penuh), dikirim di 2-4 menit terakhir.
  Sengaja tidak ikut semua 144 ronde supaya polanya mirip pemain biasa.
- **Isi gas tank** sekali sehari (default 0,005 ETH testnet = batas harian, 1.000 PT) untuk quest
  "Fuel the race" dan streak 3/7 hari. Butuh X tertaut. Kalau faucet pelit, turunkan `gas_eth_per_day` (minimal 0,001).
- **Latih kuda otomatis** pakai hay (bukan transaksi), urut `upgrade_order` (default stamina, speed, grit),
  dicek tiap 30 menit selama hay cukup. Jumlah spur per ronde ikut naik dengan stamina (30 + 3 per level).
  Matikan dengan `"auto_upgrade": false`.
- Laporan harian jam 23 KST dan peringatan saldo tipis ke Telegram.

Yang tetap **manual**: klaim faucet di https://faucet.giwa.io (dijaga anti-bot) dan quest X
(follow, repost, like, post) di akunmu sendiri. Setelah dikerjakan, klaim lewat bot.

Menyiapkan: salin bagian `giwa_sepolia`, `sign_in`, dan `pabal` dari `burner/policy.example.json` ke
`burner_policy.json`, set `"pabal": {"enabled": true}`, restart bot, isi saldo dari faucet, lalu:

| Perintah | Fungsi |
|---|---|
| `/pabal` | Laporan hari ini |
| `/pabal on` / `/pabal off` | Jalan / berhenti (`/stop` juga menghentikan Pabal) |
| `/pabal kuda <nama> <ember\|ivory\|jade\|ruby>` | Bikin kuda (sekali) |
| `/pabal x <username>` | Tautkan akun X (syarat gas quest) |
| `/pabal klaim follow\|repost\|like` | Klaim quest X yang **sudah** dikerjakan |
| `/pabal post <url>` | Verifikasi post X tentang Pabal |
| `/pabal undangan` | Klaim undangan race setelah 3 quest |

**Tanpa bot.py** (mis. belum ada `agent_config.json`): `python -m pabal run` menjalankan loop yang sama,
laporan ke Telegram lewat `TELEGRAM_BOT_TOKEN` + `PABAL_TELEGRAM_CHAT_ID` di `.env` (opsional). Perintah
lain: `python -m pabal status|on|off|kuda|x|klaim|post|undangan`. Pilih salah satu: bot.py atau
`python -m pabal run`, jangan dua-duanya untuk wallet yang sama.

**Satu wallet dengan zayro?** Boleh: transaksi dari wallet yang sama antre lewat file lock
(`.wallet-<alamat>.lock`), jadi nonce tidak bentrok. Isi `ZAYRO_ETH_RESERVE` di `.env` (mis. `0.006`)
supaya swap zayro tidak menghabiskan ETH yang dibutuhkan gas tank Pabal.

Alamat gas tank di contoh policy diambil dari API pabal.ai dan dicek 2026-11-29. Kalau situs menggantinya,
guard menolak dan bot mengirim alamat barunya; cek di explorer sebelum menambahkannya ke `allowed_contracts`. Pabal hanya waitlist poin: tidak ada token
yang dijanjikan, dan situs bilang bot tidak diinginkan, jadi risiko diskualifikasi tetap ada.

### Catatan penting

- Pakai wallet ini **hanya** untuk garapan. Jangan pindahkan aset berharga ke sana.
- Tidak ada fitur multi-wallet/sybil. Itu melanggar aturan hampir semua airdrop dan biasanya berujung diskualifikasi.
- Akses web agent defaultnya mati. Agar agent bisa membuka situs mint/garapan, nyalakan web
  dan daftarkan host-nya (lihat "Menyalakan pencarian web").
- Test guard: `pip install "web3[tester]" pytest && pytest tests/`

## zayro.trade (testnet, gasless)

`zayro/` mengotomatiskan poin [zayro.trade](https://zayro.trade), DEX perpetual di testnet
GIWA Sepolia. Semua aksinya cuma tanda tangan yang dikirim ke relayer zayro: modul ini tidak
pernah mengirim transaksi on-chain, jadi wallet-nya tidak butuh gas dan tidak bisa kehilangan dana.

```bash
python -m zayro init                                 # wallet baru di .env.zayro (izin 600)
python -m zayro setup --ref 69961778 --name namamu   # session key, referral, username, misi
python -m zayro daily                                # check-in harian + misi yang siap
python -m zayro status
```

On-chain (opsional): isi `ZAYRO_ONCHAIN=1` di `.env`. Setiap jam cron menukar ETH testnet yang ada di wallet zayro ke test USDC (transfer ETH ke alamat swap zayro, lewat Guard `burner/` dengan `zayro_policy.json`: batas 0,2 ETH/hari, hanya alamat swap yang diizinkan) dan membuka-menutup posisi kecil ($10 × 50, gasless) sebanyak `ZAYRO_TRADES_PER_DAY` kali per hari (default 1, satu per jam). ETH-nya diklaim manual dari faucet (ada captcha). Stake ZAYRO tidak diotomatiskan karena butuh `approve`, yang selalu diblokir Guard. `bash deploy/zayro.sh wallet` untuk saldo, `bash deploy/zayro.sh trade` untuk satu trade sekarang.

Mode ZAYRO (opsional): isi `ZAYRO_BURN=1`. Token ZAYRO hanya di-mint dari kerugian (saat ini 100 ZAYRO per $1 test USDC, flat sampai zayro beralih permanen ke kurva). Mode ini mengganti trade kecil dengan satu posisi leverage maksimal (margin `ZAYRO_BURN_MARGIN`, default 500) di market dan sisi yang masih punya ruang, lalu membiarkannya terlikuidasi; posisi yang malah untung ditutup setelah `ZAYRO_BURN_MAX_HOURS` jam (default 6) dan USDC-nya dipakai lagi. `bash deploy/zayro.sh burn` untuk satu putaran sekarang. Yang hilang hanya test USDC.

Misi X: `bash deploy/zayro.sh mission follow` (setelah follow) atau `mission post|quote|reply LINK_POST_X`.

Roulette: `bash deploy/zayro.sh spin` (sekali putar, potong 500 poin) dan `bash deploy/zayro.sh claim ID ALAMAT_BASE LINK_REPLY_X` kalau menang hadiah asli.

Lapor bug (misi +5.000, direview tim zayro): `bash deploy/zayro.sh bug "apa yang rusak + cara mengulanginya" [https://link]`. Tulis manual dan hanya untuk bug yang benar-benar bisa diulang.

**Gratis (tanpa bot AI):** `bash deploy/zayro.sh install`, isi `TELEGRAM_BOT_TOKEN` dan
`ALLOWED_USER_IDS` di `.env`, kirim `/start` ke bot-mu, lalu `bash deploy/zayro.sh test` dan
`bash deploy/zayro.sh run`. Cron jalan tiap jam dan lapor ke Telegram lewat Bot API biasa.
Tidak butuh kunci API Anthropic. Jangan jalankan bersamaan dengan mode bot (`ZAYRO_ENABLED=1`).

**Lewat bot Liz (otomatis):** isi `ZAYRO_ENABLED=1` (opsional `ZAYRO_REF`, `ZAYRO_NAME`) di `.env`
lalu restart. Bot membuat wallet sendiri kalau `.env.zayro` belum ada, menggarap tiap jam, dan
lapor ke Telegram hanya kalau ada yang diklaim. `/zayro` untuk garap sekarang dan lihat poin.
Tanpa bot, pasang `daily` di cron: `17 1 * * * cd ~/Claude-Code && .venv/bin/python -m zayro daily`.
Yang diklaim otomatis: check-in, referred, username, first-trade, staked, invite. Misi X (post,
quote, reply, follow) dan yang direview tim dikerjakan manual di web. Trading butuh test USDC,
dan karena faucet zayro sedang tutup, USDC didapat dengan swap test ETH di menu wallet web-nya.

- `.env.zayro` adalah kunci wallet. Backup kalau poinnya penting, dan jangan commit.
- Satu wallet saja. Poin testnet tidak punya nilai dan belum ada airdrop yang diumumkan.

## Cara kerja

- **`setup_agent.py`** dijalankan sekali. Script ini membuat *Environment* dan *Agent* di
  Claude Managed Agents, lalu menyimpan ID-nya ke `agent_config.json`.
- **`bot.py`** menerima pesan Telegram (long polling). Setiap chat mendapat satu
  *session* agent (disimpan di `sessions.json`), lalu balasan agent dikirim kembali ke Telegram.

Loop agent dan container tempat tools berjalan di-hosting oleh Anthropic. Kamu cukup
menjalankan `bot.py` di komputer atau server mana pun.

## Persiapan

1. **Token bot Telegram**: chat [@BotFather](https://t.me/BotFather), kirim `/newbot`, salin tokennya.
2. **Kunci API Anthropic**: buat di <https://platform.claude.com>.
3. Instal:

   ```bash
   python -m venv .venv
   source .venv/bin/activate          # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   cp .env.example .env               # lalu isi ANTHROPIC_API_KEY dan TELEGRAM_BOT_TOKEN
   ```

4. Buat agent (sekali saja):

   ```bash
   python setup_agent.py
   ```

5. Jalankan bot:

   ```bash
   python bot.py
   ```

Buka bot kamu di Telegram dan mulai chat. Ketik `/reset` untuk memulai percakapan baru.

## Pengaturan

| Yang ingin diubah | Caranya |
|---|---|
| Kepribadian / instruksi agent | Ubah `SYSTEM_PROMPT` di `setup_agent.py`, lalu jalankan `python setup_agent.py` lagi (agent diperbarui ke versi baru, tidak dibuat ulang) |
| Model | Ubah `MODEL` di `setup_agent.py` (default `claude-opus-5-5`) |
| Siapa yang boleh memakai bot | Isi `ALLOWED_USER_IDS` di `.env` dengan ID Telegram (cek lewat @userinfobot), dipisah koma |
| Akses internet (cari web) | Lihat di bawah |
| Skill | Ubah daftar `SKILLS` di `setup_agent.py`, lalu jalankan `python setup_agent.py` lagi |

### Menambah skill buatan sendiri

Skill adalah folder berisi `SKILL.md` (instruksi) beserta script atau file pendukung.
Unggah lewat Skills API atau Console (platform.claude.com), lalu tambahkan ID-nya ke
`SKILLS`:

```python
{"type": "custom", "skill_id": "skill_xxx", "version": "latest"},
```

### Menyalakan pencarian web

Secara default `web_search` dan `web_fetch` dimatikan. Untuk menyalakan:

1. Di `setup_agent.py`, ubah `"enabled": False` menjadi `True` pada `web_search` dan `web_fetch`.
2. Jaringan environment bertipe `limited`, sehingga tools web hanya bisa menjangkau host
   yang terdaftar. Tambahkan `"allowed_hosts": ["contoh.com", ...]` di bagian `networking`,
   atau ganti ke `{"type": "unrestricted"}`. Hati-hati: `unrestricted` membuka akses internet
   penuh untuk seluruh container, bukan hanya tools web.
3. Karena environment sudah dibuat, hapus `environment_id` dari `agent_config.json` lalu
   jalankan `python setup_agent.py` lagi.

## Catatan

- Managed Agents masih **beta**. Biaya = token model + waktu berjalan session.
  Riwayat session disimpan di akun Anthropic kamu sampai dihapus.
- Aksi yang dinilai berisiko oleh agent otomatis **ditolak** karena tidak ada yang
  menyetujuinya dari Telegram.
- Transkrip setiap session bisa dilihat di Console: platform.claude.com, menu Sessions.
