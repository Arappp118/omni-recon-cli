import os
import subprocess
import sys

BANNER = r"""
======================================================================
 ____   _____  ____    ___   _____  _   _   ____  ____   _____   ____
| __ ) | ____||  _ \  / _ \ | ____|| \ | | / ___|/ ___| | ____| / ___|
|  _ \ |  _|  | | | || | | ||  _|  |  \| || |  _ \___ \ |  _|  | |
| |_) || |___ | |_| || |_| || |___ | |\  || |_| | ___) || |___ | |___
|____/ |_____||____/  \___/ |_____||_| \_| \____||____/ |_____| \____|
                 BEDOENGSEC | OMNI-RECON ENGINE v1.0
======================================================================
"""


def print_banner():
    """Menampilkan watermark ASCII BEDOENGSEC saat tools dijalankan."""
    print(BANNER)


class OmniRecon:
    def __init__(self, domain):
        # Membersihkan format domain
        self.domain = domain.replace("https://", "").replace("http://", "").strip("/")
        self.output_dir = f"OMNI_RECON_{self.domain.replace('.', '_')}"
        
        # Konfigurasi Path Wordlist (Sesuaikan jika berbeda)
        # Umumnya di Kali: /usr/share/wordlists/dirb/common.txt
        self.wordlist = "/usr/share/wordlists/dirb/common.txt"
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def run_cmd(self, step_name, command):
        """Menjalankan perintah terminal dengan monitoring status."""
        print(f"\n[🔥] TAHAP: {step_name}")
        print(f"[*] Executing: {command[:80]}...")
        try:
            # Menggunakan shell=True agar piping (|) dan pengalihan (>) berfungsi
            subprocess.run(command, shell=True, check=True)
            print(f"[✅] {step_name} SELESAI.")
        except subprocess.CalledProcessError:
            print(f"[❌] Kendala terjadi pada {step_name}. Pastikan tool terinstall.")

    def setup_gf(self):
        """Otomatisasi instalasi GF Patterns jika belum ada."""
        gf_path = os.path.expanduser("~/.gf")
        if not os.path.exists(gf_path):
            print("[*] Setting up GF Patterns...")
            os.makedirs(gf_path)
            subprocess.run(f"git clone https://github.com/1ndianl33t/Gf-Patterns {gf_path}/temp && mv {gf_path}/temp/*.json {gf_path}/ && rm -rf {gf_path}/temp", shell=True)

    def execute(self):
        self.setup_gf()
        print(f"\n" + "="*60)
        print(f"🌟 OMNI-RECON ENGINE v1.0 - TARGET: {self.domain}")
        print("="*60)

        # 1. DISCOVERY & PROBING
        sub_file = f"{self.output_dir}/subdomains.txt"
        alive_file = f"{self.output_dir}/alive.txt"
        self.run_cmd("Subdomain Discovery", f"subfinder -d {self.domain} -all -silent -o {sub_file}")
        self.run_cmd("HTTP Probing", f"httpx -l {sub_file} -silent -nc -o {alive_file}")

        # 2. URL GATHERING (Gabungan Aktif & Pasif)
        # Katana untuk crawl aktif, GAU untuk data historis/arsip
        urls_file = f"{self.output_dir}/raw_urls.txt"
        print("\n[🚀] Gathering URLs (Katana + GAU)...")
        subprocess.run(f"katana -list {alive_file} -jc -kf all -d 3 -silent > {urls_file}", shell=True)
        subprocess.run(f"gau {self.domain} --subs --threads 10 >> {urls_file}", shell=True)

        # 3. FUZZING HIDDEN ASSETS (FFUF)
        fuzz_file = f"{self.output_dir}/fuzz_results.txt"
        if os.path.exists(self.wordlist):
            ffuf_cmd = f"ffuf -u https://{self.domain}/FUZZ -w {self.wordlist} -e .sql,.env,.bak,.zip -mc 200 -s -o {fuzz_file} -of csv"
            self.run_cmd("Directory Fuzzing", ffuf_cmd)
        else:
            print(f"[!] Skip FFUF: Wordlist tidak ditemukan di {self.wordlist}")

        # 4. VULNERABILITY SCANNING (NUCLEI)
        # Mencari miskonfigurasi, XSS, CVE, dll secara otomatis
        nuclei_file = f"{self.output_dir}/nuclei_findings.txt"
        self.run_cmd("Nuclei Scanner", f"nuclei -l {alive_file} -severity critical,high,medium -silent -o {nuclei_file}")

        # 5. SQLi CANDIDATE FILTERING (GF)
        sqli_file = f"{self.output_dir}/sqli_targets.txt"
        # Membersihkan duplikat dan memfilter parameter rentan
        self.run_cmd("Filtering SQLi Patterns", f"cat {urls_file} | sort -u | gf sqli > {sqli_file}")

        # --- FINAL ACTIONABLE SUMMARY ---
        print(f"\n" + "="*60)
        print(f"🏁 OMNI-RECON COMPLETED!")
        print(f"📂 Folder Hasil: {self.output_dir}")

        # Cek Nuclei Findings
        if os.path.exists(nuclei_file) and os.stat(nuclei_file).st_size > 0:
            print(f"\n[🚨] ALERT: Nuclei menemukan celah keamanan! Cek: {nuclei_file}")

        # Cek SQLi Candidates
        if os.path.exists(sqli_file) and os.stat(sqli_file).st_size > 0:
            count = sum(1 for _ in open(sqli_file))
            print(f"\n[🎯] SQLMap Ready: Ditemukan {count} parameter potensial.")
            print(f"👉 Perintah: sqlmap -m {sqli_file} --batch --random-agent --tamper=space2comment --dbs")
        
        print("\n" + "="*60)

if __name__ == "__main__":
    try:
        print_banner()
        target_domain = input("Masukkan Domain Target (cth: umrah.ac.id): ")
        if not target_domain:
            print("[!] Domain tidak boleh kosong.")
            sys.exit(1)
        
        recon = OmniRecon(target_domain)
        recon.execute()
    except KeyboardInterrupt:
        print("\n[!] Proses dihentikan oleh pengguna.")
