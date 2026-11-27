<div align="center">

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

# OmniRecon Engine (`v1.0`)

**Orkestrator CLI berbasis Python untuk inventaris aset web, pemetaan *attack surface*, dan audit keamanan berizin dalam satu alur otomatis yang ringkas.**

![Version](https://img.shields.io/badge/Version-1.0-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Interface](https://img.shields.io/badge/Interface-CLI%20Interactive-111827?style=for-the-badge)

</div>

---

> [!WARNING]
> **Peringatan Penggunaan (*Legal & Ethical Disclaimer*)**
> Perangkat lunak ini ditujukan **hanya untuk keperluan edukasi, penelitian keamanan, dan audit keamanan pada sistem milik sendiri atau sistem yang telah memiliki izin tertulis yang sah**. Pengguna bertanggung jawab penuh atas kepatuhan terhadap seluruh hukum, peraturan, dan kebijakan yang berlaku.

---

## ✨ Fitur Utama (`v1.0`)

Seluruh fitur berikut sesuai dengan implementasi aktual di [bedoengsec.py](bedoengsec.py):

| No | Fitur | Utilitas / Komponen | Output | Deskripsi Singkat |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Watermark & Prompt Interaktif** | `print_banner()`, `input()` | Terminal | Menampilkan banner ASCII `BEDOENGSEC` dan menerima target domain |
| 2 | **Auto-Setup Pola GF** | `setup_gf()`, `git` | `~/.gf/*.json` | Mengunduh `Gf-Patterns` otomatis jika direktori `~/.gf` belum ada |
| 3 | **Subdomain Discovery** | `subfinder` | `subdomains.txt` | Enumerasi subdomain target secara otomatis (`-all -silent`) |
| 4 | **HTTP Probing** | `httpx` | `alive.txt` | Memfilter subdomain yang merespons layanan HTTP/HTTPS |
| 5 | **URL Gathering (Aktif & Pasif)** | `katana` + `gau` | `raw_urls.txt` | Menggabungkan *crawling* aktif (`-jc -kf all -d 3`) dan arsip historis |
| 6 | **Directory & Asset Check** | `ffuf` | `fuzz_results.txt` | Memeriksa path/ekstensi sensitif (`.sql`, `.env`, `.bak`, `.zip`) bila wordlist tersedia |
| 7 | **Template Vulnerability Scan** | `nuclei` | `nuclei_findings.txt` | Memindai host aktif dengan filter keparahan `critical,high,medium` |
| 8 | **Parameter Filtering & Ringkasan** | `sort -u` + `gf sqli` | `sqli_targets.txt` | Menyaring URL unik berpola parameter dan menampilkan ringkasan akhir |

---

## 🖥️ Menu & Antarmuka (`v1.0`)

Pada versi `v1.0`, [bedoengsec.py](bedoengsec.py) menggunakan antarmuka **CLI *single-prompt* linear** (belum menggunakan menu pilihan angka atau flag `argparse` seperti `--help`). Begitu domain dimasukkan, seluruh 5 tahap dieksekusi otomatis secara berurutan.

### Tampilan Saat Dijalankan

```text
======================================================================
 ____   _____  ____    ___   _____  _   _   ____  ____   _____   ____
| __ ) | ____||  _ \  / _ \ | ____|| \ | | / ___|/ ___| | ____| / ___|
|  _ \ |  _|  | | | || | | ||  _|  |  \| || |  _ \___ \ |  _|  | |
| |_) || |___ | |_| || |_| || |___ | |\  || |_| | ___) || |___ | |___
|____/ |_____||____/  \___/ |_____||_| \_| \____||____/ |_____| \____|
                 BEDOENGSEC | OMNI-RECON ENGINE v1.0
======================================================================

Masukkan Domain Target (cth: umrah.ac.id): example.com
```

### Ringkasan Kontrol Antarmuka

| Kontrol / Input | Fungsi | Perilaku |
| :--- | :--- | :--- |
| **Input Domain** | Menentukan target audit | Menghapus `https://`, `http://`, dan `/`; input kosong akan menghentikan program |
| **Eksekusi Pipeline** | Menjalankan tahap 1–5 | Otomatis berurutan tanpa sub-menu tambahan |
| **`Ctrl + C`** | Menghentikan proses | Menangani `KeyboardInterrupt` dan keluar dengan rapi |

---

## 🔄 Alur Kerja (*Flowchart*)

```mermaid
flowchart TD
    A["Mulai: Tampilkan Banner & Input Domain"] --> B["Normalisasi Domain & Buat Folder Output<br/>(OMNI_RECON_<domain>)"]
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

## ⚙️ Logika & Algoritma Program (`bedoengsec.py`)

Inti program berada pada kelas `OmniRecon` di [bedoengsec.py](bedoengsec.py):

1. **Inisialisasi (`__init__`):** Membersihkan awalan `https://`, `http://`, dan trailing `/`, menyiapkan folder `OMNI_RECON_<domain_dengan_underscore>`, serta menetapkan path wordlist default `/usr/share/wordlists/dirb/common.txt`.
2. **Persiapan Pola (`setup_gf`):** Memeriksa `~/.gf` dan mengunduh pola `Gf-Patterns` ke `~/.gf` apabila belum tersedia.
3. **Runner Perintah (`run_cmd`):** Membungkus `subprocess.run(..., shell=True, check=True)` untuk menampilkan status progres tiap tahap (`🔥`, `✅`, `❌`).
4. **Pipeline Utama (`execute`):** Menjalankan *Subdomain Discovery & Probing* (`subfinder` → `httpx`), *URL Gathering* (`katana` + `gau`), *Directory Check* (`ffuf`), *Template Scanning* (`nuclei`), dan *Parameter Filtering* (`sort -u | gf sqli`).
5. **Ringkasan Akhir:** Mengecek keberadaan serta isi `nuclei_findings.txt` dan jumlah baris `sqli_targets.txt`, lalu menampilkannya di terminal.

---

## 📦 Prasyarat

* **Python:** `3.8+` (menggunakan pustaka standar `os`, `subprocess`, `sys`).
* **Utilitas Eksternal di `$PATH`:** `git`, `subfinder`, `httpx`, `katana`, `gau`, `ffuf`, `nuclei`, `gf`.
* **Wordlist (opsional untuk tahap FFUF):** `/usr/share/wordlists/dirb/common.txt`.

---

## 🚀 Cara Penggunaan

1. Pastikan seluruh utilitas eksternal pada bagian **Prasyarat** sudah terpasang di `$PATH`.
2. Jalankan program:
   ```bash
   python3 bedoengsec.py
   ```
3. Masukkan domain target saat diminta (misalnya `example.com`).
4. Periksa seluruh file hasil di direktori `OMNI_RECON_<domain>/`:

| File Output | Sumber | Keterangan |
| :--- | :--- | :--- |
| `subdomains.txt` | `subfinder` | Daftar subdomain yang ditemukan |
| `alive.txt` | `httpx` | Daftar host yang aktif merespons HTTP/HTTPS |
| `raw_urls.txt` | `katana` + `gau` | Gabungan URL hasil *crawling* aktif dan arsip historis |
| `fuzz_results.txt` | `ffuf` | Hasil pemeriksaan file/direktori (format CSV, jika wordlist ada) |
| `nuclei_findings.txt` | `nuclei` | Temuan template dengan tingkat keparahan `critical,high,medium` |
| `sqli_targets.txt` | `gf sqli` | Daftar URL unik terfilter berdasarkan pola parameter |

---

## 🛠️ Catatan Keterbatasan `v1.0` & Rencana Pengembangan

* **Keamanan Kode:** Mengganti `shell=True` menjadi `shell=False` dengan validasi domain ketat (*regex*), menggunakan `with open(..., encoding="utf-8")`, serta menambahkan `shutil.which()` dan `timeout` pada `subprocess.run`.
* **Antarmuka & Reliabilitas:** Menambahkan argumen CLI (`argparse`), menu mode interaktif, *logging* terstruktur, mekanisme *checkpoint/resume* berbasis `status.json`, serta deduplikasi native di Python.
* **Standar Repositori:** Menjaga `.gitignore` agar folder output `OMNI_RECON_*/` tidak ikut terunggah ke repositori publik.
