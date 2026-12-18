# PDF Studio

Website pengolah dokumen PDF gratis, tanpa login, tanpa watermark. Frontend Vue 3 + Vite + Tailwind CSS, backend Python FastAPI. Semua berkas diproses sementara dengan identitas acak dan dihapus otomatis.

## Fitur

| Kategori | Tools |
| --- | --- |
| Atur PDF | Gabungkan, pisahkan, atur urutan halaman, putar, hapus halaman, ekstrak halaman |
| Optimasi PDF | Kompres (tiga tingkat), perbaiki, optimalkan |
| Konversi | PDF ↔ Word, PDF ↔ Excel, PDF ↔ PowerPoint, JPG → PDF, PDF → JPG, HTML → PDF |
| Edit PDF | Nomor halaman, watermark, lindungi, buka kunci, tanda tangan visual, crop, metadata |
| Lanjutan | OCR, ekstrak teks, bandingkan PDF, scan ke PDF |

Setiap tool memiliki halaman dan layanan backend tersendiri di `backend/app/services/`.

---

## Instalasi di Windows

### 1. Prasyarat

- Python 3.12 (centang **Add Python to PATH**): https://www.python.org/downloads/windows/
- Node.js 20 LTS atau lebih baru: https://nodejs.org/
- Opsional:
  - **LibreOffice** — untuk konversi Word/Excel/PowerPoint → PDF dengan tata letak penuh. Tanpa LibreOffice, aplikasi memakai konverter teks bawaan.
  - **Tesseract OCR** — untuk tool OCR. Unduh installer UB Mannheim: https://github.com/UB-Mannheim/tesseract/wiki
  - **Indonesian language data** (`ind.traineddata`) jika ingin OCR bahasa Indonesia.

### 2. Backend

Buka PowerShell di folder `backend`:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Frontend

Buka terminal kedua di folder `frontend`:

```powershell
npm install
npm run dev
```

Buka `http://localhost:5173`. Vite meneruskan permintaan `/api/*` ke backend di port 8000.

### 4. Mode produksi (satu server)

```powershell
cd frontend
npm run build
cd ..\backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

FastAPI menyajikan `frontend/dist` serta endpoint API pada alamat yang sama. Buka `http://localhost:8000`.

---

## Konfigurasi

Semua pengaturan memakai environment variable. Nilai bawaan suitable untuk VPS 2 GB RAM.

| Variable | Default | Keterangan |
| --- | --- | --- |
| `PDFSTUDIO_JOBS_DIR` | `backend/storage/jobs` | Folder sementara (UUID) |
| `PDFSTUDIO_MAX_FILE_SIZE` | `62914560` | Batas per file (60 MB) |
| `PDFSTUDIO_MAX_TOTAL_SIZE` | `188743680` | Batas total per permintaan (180 MB) |
| `PDFSTUDIO_MAX_FILES` | `20` | Jumlah file per permintaan |
| `PDFSTUDIO_MAX_PAGES` | `500` | Batas halaman per dokumen |
| `PDFSTUDIO_JOB_TTL` | `1800` | Masa simpan hasil (detik) |
| `PDFSTUDIO_CLEANUP_INTERVAL` | `60` | Interval pembersihan (detik) |
| `PDFSTUDIO_PROCESS_TIMEOUT` | `180` | Batas waktu proses per job (detik) |
| `PDFSTUDIO_PROCESS_MEMORY_MB` | `1200` | Batas memori worker |
| `PDFSTUDIO_MAX_CONCURRENT_JOBS` | `2` | Jumlah worker aktif maksimal |
| `PDFSTUDIO_LIBREOFFICE` | auto | Path lengkap `soffice.exe` |
| `PDFSTUDIO_TESSERACT` | auto | Path lengkap `tesseract.exe` |
| `PDFSTUDIO_FONT` | auto | Font TTF untuk teks hasil konversi |

Contoh PowerShell:

```powershell
$env:PDFSTUDIO_MAX_CONCURRENT_JOBS = "2"
$env:PDFSTUDIO_TESSERACT = "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

Contoh `systemd` (`/etc/systemd/system/pdfstudio.service`) ada di bagian aaPanel.

---

## API

| Endpoint | Fungsi |
| --- | --- |
| `GET /api/health` | Pemeriksaan layanan |
| `GET /api/tools` | Daftar tool dan batasannya |
| `POST /api/jobs/{tool}` | Unggah file + opsi (FormData), mengembalikan `job_id` |
| `GET /api/jobs/{job_id}` | Status, progres, dan hasil |
| `GET /api/jobs/{job_id}/download` | Unduh berkas hasil |
| `POST /api/preview` | Buat pratinjau PDF |
| `GET /api/preview/{id}/info` | Jumlah halaman pratinjau |
| `GET /api/preview/{id}/page/{n}` | Gambar halaman (`?thumb=1` untuk thumbnail) |

Contoh alur: `POST` → polling `GET /api/jobs/{id}` setiap 450 ms → unduh saat `status = done`.

### Keamanan

- Validasi ekstensi, MIME, dan tanda tangan biner file.
- Nama file dibersihkan; berkas disimpan dengan nama UUID.
- Setiap job berjalan di subprocess terpisah dengan batas waktu, memori, prioritas CPU, dan jumlah worker.
- Input dihapus segera setelah worker selesai; seluruh folder job dihapus setelah TTL.
- Tidak ada database, akun, atau penyimpanan permanen.

---

## Deployment VPS dengan aaPanel

1. Install aaPanel, lalu di **App Store** pasang **Nginx**, **Python Project Manager**, dan **Node.js** (hanya dipakai saat build).
2. Buat situs statis di aaPanel, lalu matikan atau biarkan root directory mengarah ke `backend` (FastAPI yang menyajikan `frontend/dist`).
3. Unggah proyek ke `/www/wwwroot/pdfstudio` dan jalankan:

```bash
cd /www/wwwroot/pdfstudio/frontend
npm install
npm run build

cd /www/wwwroot/pdfstudio/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

4. Pasang LibreOffice dan Tesseract bila ingin fitur konversi Office penuh dan OCR:

```bash
apt update
apt install -y libreoffice tesseract-ocr tesseract-ocr-ind
```

5. Buat service systemd `/etc/systemd/system/pdfstudio.service`:

```ini
[Unit]
Description=PDF Studio
After=network.target

[Service]
Type=simple
User=www
Group=www
WorkingDirectory=/www/wwwroot/pdfstudio/backend
Environment=PDFSTUDIO_JOBS_DIR=/www/wwwroot/pdfstudio/backend/storage/jobs
Environment=PDFSTUDIO_MAX_CONCURRENT_JOBS=2
Environment=PDFSTUDIO_PROCESS_TIMEOUT=180
Environment=PDFSTUDIO_PROCESS_MEMORY_MB=1200
ExecStart=/www/wwwroot/pdfstudio/backend/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable --now pdfstudio
```

6. Di aaPanel, buka situs → **Reverse Proxy** → tambahkan proxy ke `http://127.0.0.1:8000`, path `/`. Aktifkan HTTPS gratis (Let's Encrypt).
7. Pastikan `client_max_body_size 200m;` pada konfigurasi Nginx situs.
8. Buka `https://domainanda.com/api/health`; respons harus `{"status":"ok"}`.

---

## Pengujian

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest tests -q
```

Build frontend:

```powershell
cd frontend
npm run build
```

---

## Lisensi pustaka

Pustaka utama: FastAPI (MIT), Vue 3 (MIT), Vite (MIT), Tailwind CSS (MIT), Lucide (ISC), PyMuPDF (AGPL-3.0 / komersial), pypdf (BSD-3-Clause), Pillow (HPND), pdf2docx (MIT), pdfplumber (MIT), openpyxl (MIT), xlrd (BSD-2-Clause), python-pptx (MIT), reportlab (BSD-3-Clause), xhtml2pdf (BSD-3-Clause), pytesseract (Apache-2.0), psutil (BSD-3-Clause). Tesseract OCR (Apache-2.0) dan LibreOffice (MPL-2.0) adalah program eksternal opsional.

Periksa kembali lisensi PyMuPDF jika aplikasi akan dipakai untuk tujuan komersial tertutup; lisensi komersial tersedia dari Artifex.
