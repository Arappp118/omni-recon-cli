# OmniRecon Engine (`v1.0`)

```text
======================================================================
 ____   _____  ____    ___   _____  _   _   ____  ____   _____   ____
| __ ) | ____||  _ \  / _ \ | ____|| \ | | / ___|/ ___| | ____| / ___|
|  _ \ |  _|  | | | || | | ||  _|  |  \| || |  _ \___ \ |  _|  | |
| |_) || |___ | |_| || |_| || |___ | |\  || |_| | ___) || |___ | |___
|____/ |_____||____/  \___/ |_____||_| \_| \____||____/ |_____| \____|
                 BEDOENGSEC | OMNI-RECON ENGINE v1.0
======================================================================
```

Orkestrator CLI berbasis Python untuk mengotomatiskan alur kerja inventaris aset web, pemetaan *attack surface*, dan audit keamanan berizin dalam satu eksekusi linear yang ringkas.

> **Versi Saat Ini:** `v1.0` (sesuai `OMNI-RECON ENGINE v1.0` pada [bedoengsec.py](bedoengsec.py))

---

## Peringatan Penggunaan (*Legal & Ethical Disclaimer*)

Perangkat lunak ini ditujukan **hanya untuk keperluan edukasi, penelitian keamanan, dan audit keamanan pada sistem milik sendiri atau sistem yang telah memiliki izin tertulis yang sah**. Pengguna bertanggung jawab penuh atas kepatuhan terhadap seluruh hukum, peraturan, dan kebijakan yang berlaku.

---

## Alur Kerja (*Flowchart*)

```mermaid
flowchart TD
    A["Mulai: Input Domain Target"] --> B["Normalisasi Domain & Buat Folder Output<br/>(OMNI_RECON_<domain>)"]
    B --> C{"Cek ~/.gf"}
    C -- Belum ada --> D["Clone Gf-Patterns ke ~/.gf"]
    C -- Sudah ada --> E["Tahap 1: Subdomain Discovery (subfinder)"]
    D --> E
    E --> F["HTTP Probing Host Aktif (httpx)<br/>-> alive.txt"]
    F --> G["Tahap 2: URL Gathering<br/>(katana + gau -> raw_urls.txt)"]
    G --> H{"Tahap 3: Cek Wordlist FFUF"}
    H -- Tersedia --> I["Directory/Asset Check (ffuf)<br/>-> fuzz_results.txt"]
    H -- Tidak ditemukan --> J["Skip FFUF"]
    I --> K["Tahap 4: Template Vulnerability Scan<br/>(nuclei -> nuclei_findings.txt)"]
    J --> K
    K --> L["Tahap 5: Filtering Pola Parameter<br/>(sort -u | gf sqli -> sqli_targets.txt)"]
    L --> M["Ringkasan Hasil Akhir di Terminal"]
```

---

## Logika & Algoritma Program (`bedoengsec.py`)

Inti program berada di dalam kelas `OmniRecon` pada [bedoengsec.py](bedoengsec.py) dengan alur logika sebagai berikut:

1. **Inisialisasi & Sanitasi Dasar (`__init__`):**
   * Menghapus awalan `https://`, `http://`, dan trailing `/` dari input domain.
   * Menentukan nama direktori output `OMNI_RECON_<domain_dengan_underscore>` dan membuatnya otomatis jika belum ada.
   * Menetapkan *path* wordlist default ke `/usr/share/wordlists/dirb/common.txt`.
2. **Persiapan Pola (`setup_gf`):**
   * Memeriksa keberadaan direktori `~/.gf`. Jika belum tersedia, skrip mengunduh pola `Gf-Patterns` ke `~/.gf` dan membersihkan file sementara.
3. **Eksekusi Perintah Eksternal (`run_cmd`):**
   * Membungkus `subprocess.run(..., shell=True, check=True)` untuk menampilkan nama tahap, potongan perintah, serta status berhasil (`✅`) atau gagal (`❌`).
4. **Pipeline Utama (`execute`):**
   * **Tahap 1 — Discovery & Probing:** Menjalankan `subfinder` (`subdomains.txt`), lalu memvalidasi host yang merespons HTTP/HTTPS menggunakan `httpx` (`alive.txt`).
   * **Tahap 2 — URL Gathering:** Mengumpulkan URL aktif melalui `katana` (dari `alive.txt`) dan arsip historis melalui `gau` (berdasarkan domain utama), lalu menyimpannya ke `raw_urls.txt`.
   * **Tahap 3 — Directory/Asset Check:** Jika file wordlist ditemukan, menjalankan `ffuf` terhadap `https://<domain>/FUZZ` untuk memeriksa ekstensi umum (`.sql`, `.env`, `.bak`, `.zip`) dengan filter status `200` ke `fuzz_results.txt` (format CSV).
   * **Tahap 4 — Template Scanning:** Menjalankan `nuclei` terhadap `alive.txt` dengan tingkat keparahan `critical,high,medium` dan menyimpan hasilnya ke `nuclei_findings.txt`.
   * **Tahap 5 — Filtering Kandidat Parameter:** Menghapus duplikasi URL (`sort -u`) dan menyaring pola parameter menggunakan `gf sqli` ke `sqli_targets.txt`.
5. **Ringkasan Akhir:**
   * Memeriksa ukuran file `nuclei_findings.txt` dan jumlah baris `sqli_targets.txt`, lalu mencetak ringkasan lokasi hasil di terminal.

---

## Prasyarat

* **Python:** `3.8+` (hanya menggunakan pustaka standar `os`, `subprocess`, `sys`).
* **Utilitas Eksternal di `$PATH`:**
  * `git`
  * `subfinder`
  * `httpx`
  * `katana`
  * `gau`
  * `ffuf`
  * `nuclei`
  * `gf`
* **Wordlist (opsional untuk tahap FFUF):** `/usr/share/wordlists/dirb/common.txt`

---

## Cara Penggunaan

1. Pastikan seluruh utilitas eksternal di atas sudah terpasang dan dapat dipanggil dari terminal.
2. Jalankan skrip menggunakan Python:
   ```bash
   python3 bedoengsec.py
   ```
3. Masukkan domain target saat diminta oleh *prompt* interaktif (tanpa protokol jika diinginkan, misalnya `example.com`).
4. Tekan `Ctrl+C` kapan saja untuk menghentikan proses (`KeyboardInterrupt`).
5. Periksa seluruh file keluaran di dalam direktori `OMNI_RECON_<domain>/`:
   * `subdomains.txt` — daftar subdomain hasil `subfinder`
   * `alive.txt` — daftar host aktif hasil `httpx`
   * `raw_urls.txt` — gabungan URL dari `katana` dan `gau`
   * `fuzz_results.txt` — hasil pemeriksaan `ffuf` (format CSV, jika wordlist tersedia)
   * `nuclei_findings.txt` — temuan template `nuclei`
   * `sqli_targets.txt` — daftar URL terfilter oleh `gf sqli`

---

## Catatan Keterbatasan `v1.0` & Rencana Pengembangan

Sebelum dipublikasikan atau dikembangkan ke versi berikutnya, beberapa peningkatan teknis yang direkomendasikan antara lain:
* **Keamanan Kode:** Mengganti `shell=True` menjadi `shell=False` dengan validasi format domain ketat (*regex*), menggunakan `with open(..., encoding="utf-8")` pada pembacaan file, serta menambahkan `shutil.which()` dan `timeout` pada `subprocess.run`.
* **Antarmuka & Reliabilitas:** Menambahkan argumen CLI (`argparse`), sistem *logging* terstruktur, mekanisme *checkpoint/resume* berbasis `status.json`, dan deduplikasi native di Python.
* **Kesiapan Git:** Menambahkan `.gitignore` agar direktori hasil `OMNI_RECON_*/` tidak ikut terunggah ke repositori publik.
