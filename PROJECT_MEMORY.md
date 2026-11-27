# Project Memory & Handoff Context (`OmniRecon v1.0`)

Dokumen ini adalah ringkasan memori percakapan dan konteks proyek agar AI, perangkat, maupun akun lain dapat langsung memahami status proyek, keputusan desain, dan rencana revisi berikutnya tanpa kehilangan konteks.

---

## 1. Identitas & Status Proyek Saat Ini
* **Nama Proyek:** `OmniRecon Engine`
* **Versi Aktif:** `v1.0` (tertulis pada `bedoengsec.py`: `BEDOENGSEC | OMNI-RECON ENGINE v1.0`)
* **Lokasi Workspace:** `/media/wh4/6BB1-EF30/TOOLS/PENTES_URL/TOOLS_BEDONGSEC`
* **File Utama:** `bedoengsec.py` (sebelumnya `2.py`, telah diganti nama menjadi `bedoengsec.py` dan ditambahkan watermark ASCII `BEDOENGSEC`)
* **Dokumentasi:** `README.md` (mendokumentasikan arsitektur `v1.0`)
* **Status Git:** Sudah diinisialisasi (`main`), terhubung ke `origin` (`git@github.com:Arappp118/omni-recon-cli.git`), memiliki `.gitignore` yang mengecualikan `OMNI_RECON_*/`.
* **Peringatan Penting Sebelum Push ke GitHub:** Di dalam workspace terdapat 4 folder hasil eksekusi sebelumnya (`OMNI_RECON_admaka_umrah_ac_id`, `OMNI_RECON_discourse_fornax_sciencecloud_nasa_gov`, `OMNI_RECON_natunakab_go_id`, `OMNI_RECON_tanjungpinangkota_go_id`) yang sudah diabaikan oleh `.gitignore`.

---

## 2. Ringkasan Teknis `bedoengsec.py` (`v1.0`)
* **Kelas & Metode:**
  * `OmniRecon.__init__(domain)`: Membersihkan `https://`, `http://`, `/`, membuat folder `OMNI_RECON_<domain>`, dan mengatur `self.wordlist = "/usr/share/wordlists/dirb/common.txt"`.
  * `OmniRecon.run_cmd(step_name, command)`: Menjalankan perintah shell via `subprocess.run(command, shell=True, check=True)`.
  * `OmniRecon.setup_gf()`: Meng-clone `1ndianl33t/Gf-Patterns` ke `~/.gf` jika direktori tersebut belum ada.
  * `OmniRecon.execute()`: Menjalankan 5 tahap linear:
    1. `subfinder` -> `subdomains.txt`, dilanjutkan `httpx` -> `alive.txt`.
    2. `katana` + `gau` -> `raw_urls.txt` (saat ini dipanggil langsung dengan `subprocess.run(..., shell=True)` di luar `run_cmd`).
    3. `ffuf` pada `https://{self.domain}/FUZZ` (hanya domain utama, jika wordlist tersedia) -> `fuzz_results.txt`.
    4. `nuclei` pada `alive.txt` (`-severity critical,high,medium`) -> `nuclei_findings.txt`.
    5. `cat raw_urls.txt | sort -u | gf sqli` -> `sqli_targets.txt`.
  * Entry point `__main__`: Menerima target lewat `input()` interaktif dan menangani `KeyboardInterrupt`.

---

## 3. Ringkasan Diskusi & Perbandingan Sebelumnya
1. **Perbandingan dengan `phims403/lazyhunter`:**
   * `bedoengsec.py` unggul dari sisi kesederhanaan (1 file) dan sudah menyertakan `ffuf` + `gf sqli`.
   * `lazyhunter` memiliki CLI flags (`-t`, `-l`, `-dps`, `-sens`, `-tov`, `-s`), multi-tool subdomain/URL (`assetfinder`, `waybackurls`), `SecretFinder`, pemisahan scan `nuclei`, *log-based resume system*, notifikasi Telegram, serta `setup.sh`.
2. **Evaluasi Kelemahan Kode `bedoengsec.py` (Temuan Audit Kode):**
   * **Command Injection Risk:** Penggunaan `shell=True` dengan input domain yang hanya dibersihkan parsial (`replace`/`strip`).
   * **File Handling:** `open(sqli_file)` di baris 85 tidak memakai blok `with` maupun `encoding="utf-8"`.
   * **Error Handling Tidak Seragam:** `katana` dan `gau` (baris 53-54) tidak melewati `run_cmd` dan tidak memiliki `timeout` atau pengecekan binary (`shutil.which`).
   * **Hardcoded Input/Path:** Belum ada `argparse`, konfigurasi eksternal, maupun sistem checkpoint/resume.

---

## 4. Roadmap Perbaikan & Upgrade yang Disepakati (Belum Diterapkan ke `bedoengsec.py`)
Jika pada sesi berikutnya pengguna meminta perombakan, update, atau revisi ke versi selanjutnya (misalnya `v1.1` / `v2.0`), fokus perbaikan *software engineering* yang sudah dibahas adalah:

1. **Secure Coding & Validasi:**
   * Validasi domain ketat dengan *regex* (`DOMAIN_RE`).
   * Mengganti `shell=True` menjadi `shell=False` dengan *list* argumen + penulisan stdout langsung di Python + `timeout` pada `subprocess.run`.
   * Pre-flight check ketersediaan binary menggunakan `shutil.which()`.
   * Menggunakan `pathlib.Path` dan `with open(..., encoding="utf-8")`.
2. **Arsitektur CLI & Reliabilitas:**
   * Menambahkan `argparse` (`--domain`, `--output`, `--wordlist`, `--timeout`, `--threads`, `--dry-run`).
   * Sistem *logging* ke konsol & file (`logging`).
   * Mekanisme checkpoint/resume berbasis file `status.json` + penanganan sinyal `SIGINT`/`SIGTERM` (*graceful shutdown*).
   * Deduplikasi native di Python (menggantikan *piping* `cat | sort -u`).
   * Output terstruktur (JSON / SARIF) untuk integrasi laporan audit.
3. **Kualitas, Testing, & GitHub Readiness:**
   * Penambahan unit test `pytest` dengan `unittest.mock` (mem-mock `subprocess.run` dan validasi domain).
   * Menambahkan `.gitignore`, `requirements.txt` / `pyproject.toml`, dan `LICENSE`.
   * Opsi nama repo GitHub yang disarankan: `omnirecon`, `omni-recon-cli`, atau `omnirecon-asm`.

---

## 5. Panduan Singkat untuk AI di Sesi Baru
* **Bahasa komunikasi utama pengguna:** Bahasa Indonesia.
* **Hal pertama yang perlu dilakukan saat melanjutkan:** Baca `bedoengsec.py`, `README.md`, dan `PROJECT_MEMORY.md`, lalu cek `git status` serta isi direktori kerja untuk memverifikasi kondisi terbaru sebelum mengubah file apa pun.
