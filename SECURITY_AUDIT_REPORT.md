# Laporan Audit Keamanan & Kerentanan (Security Audit Report)

**Proyek:** Sushi AI (`analisi_for_research_2`)  
**Tanggal Audit:** 5 Desember 2026  
**Cakupan:** Dependensi Backend (`backend/Env`, `requirements.txt`, `pyproject.toml`), Dependensi Frontend (`frontend/package.json`, `bun.lock`), serta Kode Sumber (`backend/` & `frontend/src/`)

---

## 1. Ringkasan Eksekutif

Audit dilakukan melalui pemindaian dependensi otomatis (`bun audit` untuk ekosistem JavaScript/Bun dan kueri basis data **OSV.dev** terhadap 99 paket Python terpasang di `backend/Env`) serta peninjauan manual kode sumber aplikasi.

| Kategori | Critical | High | Medium | Low / Info | Total |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Dependensi Frontend (`bun audit`)** | 4 | 3 | 10 | 2 | **19** *(seluruhnya di `devDependencies`)* |
| **Dependensi Backend (OSV.dev, 99 paket)** | 0 | 0 | 0 | 1 | **1** *(ketiadaan lockfile / unpinned `>=`)* |
| **Kode Sumber & Konfigurasi** | 0 | 0 | 3 | 3 | **6** |

> **Catatan Positif:**
> - Seluruh 99 paket Python yang terpasang di `backend/Env` bersih dari CVE yang diketahui pada OSV.dev saat audit dijalankan.
> - `portal.html` (`syntaxHighlight`) telah melakukan *HTML escaping* (`&`, `<`, `>`) sebelum merender ke `innerHTML`.
> - Backend sudah memiliki mekanisme *Model Lock* & verifikasi SHA-256 (`validate_model_lock`), serta tidak ditemukan *hardcoded secret* atau pemanggilan `shell=True` / `eval()` / `exec()`.

---

## 2. Audit Dependensi

### 2.1 Frontend (`frontend/package.json` & `frontend/bun.lock`)

Hasil eksekusi `bun audit` menemukan **19 kerentanan** (**4 Critical, 3 High, 10 Moderate, 2 Low**). Seluruh kerentanan berasal dari `devDependencies` (`vitest` dan `eslint`) sehingga tidak ikut ter-bundle ke *production build* Next.js, namun tetap berisiko pada lingkungan pengembangan (*local dev*) dan *CI/CD*.

| Paket & Versi | Jalur Dependensi | Tingkat | Ringkasan Kerentanan & Referensi |
| :--- | :--- | :---: | :--- |
| `vitest@2.1.9` | Direct (`devDependencies`) | **Critical** | Eksekusi & pembacaan file sembarang saat Vitest UI server aktif (`<3.2.6`) — `GHSA-5xrq-8626-4rwp` |
| `tinypool@1.1.1` | `vitest › tinypool` | **Critical** (×2) | *Prototype Pollution* pada opsi worker/`run()` yang dapat memicu *Remote Code Execution* (`<=2.1.0` / `<2.1.2`) — `GHSA-5gmw-xhrv-c9v3`, `GHSA-85c8-ppgw-ccpr` |
| `cross-spawn@7.0.6` | `eslint › cross-spawn` | **Critical** (×1), **High** (×2) | *Command/Argument Injection* di Windows saat menjalankan file batch atau argumen dengan backslash (`<7.1.0` / `<7.1.1`) — `GHSA-ghv9-86vm-4v8m`, `GHSA-m6qr-m48x-3xhh`, `GHSA-w3gc-668g-rf8f` |
| `vite@5.4.21` | `vitest › vite-node › vite` | **High** (×1), **Moderate** (×6), **Low** (×1) | *Bypass* pengecekan `fs.existsSync()` pada `launch-editor` di Windows, *path traversal* `.map`, *bypass* `server.fs.allow`/`deny`, dan *cross-origin script execution* (`<=6.4.3`) — `GHSA-587h-7wmj-h5pm`, `GHSA-4w7w-66w2-5vf9`, `GHSA-rq7h-c2jc-7f22`, `GHSA-9jrq-w75r-8gcw`, dll. |
| `@vitest/mocker@2.1.9` | `vitest › @vitest/mocker` | **Moderate** (×2) | *Path Traversal / Arbitrary File Read* via *redirect mock* dan injeksi kode via registrasi *manual mock* tanpa autentikasi — `GHSA-82fw-gwwq-j7x9`, `GHSA-qxg6-89mg-rqv8` |
| `esbuild@0.21.5` | `vitest › vite-node › vite › esbuild` | **Moderate** | Website eksternal dapat mengirim request ke *dev server* dan membaca responsnya (`<=0.24.2`) — `GHSA-67mh-4wv8-2f99` |
| `minimatch@3.1.5, 11.0.9` | `eslint`, `@typescript-eslint/*` | **Low** | *Cache-key weighting bypass* pada *shared matcher cache* (`GHSA-3924-r96c-gp9w`) |

#### Mitigasi Dependensi Frontend
1. Jalankan pembaruan paket untuk menaikkan `vitest` (ke `>=4.1.12` atau versi stabil terbaru yang mempatch `tinypool`, `vite`, `esbuild`, dan `@vitest/mocker`) serta memperbarui `cross-spawn` dan `minimatch`:
   ```bash
   cd frontend
   bun audit fix --latest
   bun run typecheck && bun run test
   ```
2. Jangan pernah mengekspos Vitest UI (`vitest --ui`) atau *dev server* ke jaringan publik (`0.0.0.0`).

---

### 2.2 Backend (`backend/requirements.txt`, `backend/pyproject.toml`, `backend/Env`)

- **Pemeriksaan CVE (OSV.dev):** Dari **99 paket** Python yang terpasang di `backend/Env` (termasuk `fastapi 0.165.0`, `starlette 1.10.0`, `torch 2.15.0`, `ultralytics 8.4.218`, `pillow 13.0.0`, `uvicorn 0.54.0`, `urllib3 2.8.0`), **tidak ditemukan kerentanan CVE aktif** saat audit dilakukan.
- **DEP-PY-01 (Low) — Ketiadaan Lockfile & Batas Versi Terbuka (`>=`):**
  - **Lokasi:** `backend/requirements.txt:1-28`, `backend/pyproject.toml:15-33`
  - **Risiko:** Seluruh dependensi hanya menggunakan batas bawah `>=` tanpa file *lock* (`requirements.lock` / `uv.lock`) atau *hash pinning*. Instalasi ulang di lingkungan baru dapat menarik versi baru yang rentan (*supply-chain risk*) atau tidak kompatibel.
  - **Mitigasi:** Kunci versi pasti (*pinned lockfile*) untuk produksi:
    ```bash
    backend/Env/bin/python -m pip freeze > backend/requirements.lock
    ```

---

## 3. Audit Kode Sumber & Konfigurasi

### [MEDIUM] CODE-01: Kebocoran Informasi Internal pada Handler Error 500
- **Lokasi:** `backend/api/core/errors.py:57-69`
- **Temuan:** `unhandled_exception_handler` selalu mengembalikan tipe exception dan pesan mentah `str(exc)` ke klien:
  ```python
  "details": {"type": exc.__class__.__name__, "info": str(exc)}
  ```
- **Dampak:** Saat terjadi kegagalan tak terduga di produksi, pesan `str(exc)` dapat membocorkan *path* direktori internal server, struktur modul, atau detail konfigurasi sistem.
- **Mitigasi:** Tampilkan detail exception hanya ketika `settings.DEBUG` bernilai `True`, dan catat detail lengkapnya ke *server-side logger* saja:
  ```python
  from backend.api.core.config import settings
  import logging

  logger = logging.getLogger("sushi_ai_api")

  @app.exception_handler(Exception)
  async def unhandled_exception_handler(request: Request, exc: Exception):
      logger.exception("Unhandled exception on %s %s", request.url.path, request.method)
      details = {"type": exc.__class__.__name__, "info": str(exc)} if settings.DEBUG else None
      return JSONResponse(
          status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
          content={
              "status": "ERROR",
              "error": {
                  "code": "INTERNAL_SERVER_ERROR",
                  "message": "An unexpected error occurred during processing.",
                  "details": details,
              },
          },
      )
  ```

---

### [MEDIUM] CODE-02: Pembacaan Upload Penuh ke Memori Sebelum Cek Ukuran & Risiko Image Bomb
- **Lokasi:** `backend/api/routers/inference.py:67-96`, `backend/machine_learning/yolo_service.py:128-133`
- **Temuan:**
  1. `contents = await image.read()` (`inference.py:80`) membaca **seluruh** body file ke RAM terlebih dahulu baru memeriksa `len(contents) > settings.MAX_UPLOAD_SIZE_BYTES`.
  2. Validasi format hanya memeriksa ekstensi nama file (`Path(filename).suffix.lower()`), tanpa memeriksa *magic bytes* atau `content_type`.
  3. Tidak ada batas dimensi piksel gambar (`width * height`) sebelum `cv2.imdecode` maupun sebelum `cv2.resize`.
- **Dampak:** Klien dapat mengirim payload berukuran ratusan MB untuk memicu lonjakan RAM (*Denial of Service*), atau mengirim gambar terkompresi berukuran kecil namun beresolusi ekstrem (*decompression bomb*, misal `30000×30000 px`) yang menghabiskan memori saat `imdecode`.
- **Mitigasi:**
  1. Baca upload secara bertahap (*chunked read*) dan hentikan segera jika melewati `MAX_UPLOAD_SIZE_BYTES`:
     ```python
     chunks = []
     total_size = 0
     while chunk := await image.read(1024 * 1024):  # 1 MB per chunk
         total_size += len(chunk)
         if total_size > settings.MAX_UPLOAD_SIZE_BYTES:
             raise HTTPException(
                 status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                 detail="File size exceeds maximum allowed limit of 10 MB.",
             )
         chunks.append(chunk)
     contents = b"".join(chunks)
     ```
  2. Validasi *magic bytes* (JPEG `\xff\xd8\xff`, PNG `\x89PNG`, WebP `RIFF....WEBP`) serta batasi dimensi maksimum (misal `MAX_DIMENSION = 8192` piksel atau `MAX_PIXELS = 25_000_000`) setelah membaca header/dekode.
  3. Sanitasi `filename` (gunakan `Path(filename).name`) sebelum dikembalikan pada `ImageMetadataResponse`.

---

### [MEDIUM] CODE-03: Ketiadaan Rate Limiting, Batas Konkurensi GPU, dan Eksposur Dokumentasi API
- **Lokasi:** `backend/api/routers/inference.py:28-57`, `backend/machine_learning/yolo_service.py:150-185`, `backend/api/main.py:71-78`
- **Temuan:**
  1. Endpoint `POST /api/v1/inference/analyze` menjalankan inferensi YOLOv8 (termasuk *fallback* TTA + *4-tile slicing* saat 0 deteksi) tanpa *rate limiting*, tanpa *concurrency semaphore*, dan tanpa autentikasi/API key.
  2. `docs_url="/docs"` dan `redoc_url="/redoc"` selalu aktif tanpa memandang `settings.ENV`.
- **Dampak:** Permintaan paralel berulang dapat memenuhi VRAM GPU (`cuda:0`) atau CPU *threadpool* hingga menyebabkan *Out of Memory* / *service outage*.
- **Mitigasi:**
  1. Tambahkan `asyncio.Semaphore` (misal maks 2–4 inferensi bersamaan) atau *rate limiter* (misal `slowapi`) pada `/api/v1/inference/analyze`.
  2. Nonaktifkan Swagger/ReDoc pada lingkungan produksi:
     ```python
     is_dev = settings.ENV == "development"
     app = FastAPI(
         ...,
         docs_url="/docs" if is_dev else None,
         redoc_url="/redoc" if is_dev else None,
     )
     ```
  3. Jika API akan di-deploy ke jaringan publik, tambahkan autentikasi *API Key* (`X-API-Key` header) pada router inferensi.

---

### [LOW] CODE-04: Konfigurasi `HOST="0.0.0.0"` Default & CORS `allow_headers=["*"]` dengan `allow_credentials=True`
- **Lokasi:** `backend/api/core/config.py:81,85-98`, `backend/api/main.py:81-87`
- **Temuan:**
  1. `HOST` default ke `"0.0.0.0"`, sehingga saat dijalankan secara lokal server otomatis terbuka ke seluruh antarmuka jaringan (LAN/Wi-Fi).
  2. `CORSMiddleware` menggunakan `allow_credentials=True` bersama `allow_headers=["*"]` dan daftar `CORS_ORIGINS` *hardcoded* (belum membaca dari environment variable untuk produksi).
- **Mitigasi:**
  - Ubah default `SUSHI_HOST` menjadi `"127.0.0.1"` untuk pengembangan lokal (override ke `0.0.0.0` hanya di container/reverse proxy produksi).
  - Muat `CORS_ORIGINS` dari `os.getenv("SUSHI_CORS_ORIGINS", ...)` dan batasi `allow_headers` secara eksplisit (misal `["Content-Type", "Authorization", "X-API-Key"]`), serta set `allow_credentials=False` jika API tidak memakai cookie/session.

---

### [LOW] CODE-05: Ketiadaan HTTP Security Headers
- **Lokasi:** `backend/api/main.py:90-99`, `frontend/next.config.mjs`
- **Temuan:** Respons HTTP dari backend (termasuk Developer Portal `portal.html`) dan frontend belum menyertakan header keamanan standar (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`).
- **Mitigasi:**
  - Tambahkan pada middleware FastAPI di `backend/api/main.py`:
    ```python
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    ```
  - Tambahkan konfigurasi `headers()` pada `frontend/next.config.mjs` dengan header serupa.

---

### [LOW] CODE-06: Risiko Deserialisasi Bobot Model (`.pt`) Jika Model Lock Dinonaktifkan
- **Lokasi:** `backend/machine_learning/yolo_service.py:36`, `backend/api/core/config.py:106-121`
- **Temuan:** `YOLO(str(self.model_path))` memuat checkpoint PyTorch `.pt` (berbasis `pickle`). Walaupun `config.py` sudah memiliki `MODEL_LOCK_MODE="strict"` dan verifikasi SHA-256, variabel lingkungan `SUSHI_MODEL_PATH` dan `SUSHI_MODEL_LOCK_MODE` dapat menonaktifkan pengecekan jika diubah ke mode non-strict.
- **Mitigasi:** Pastikan `SUSHI_MODEL_LOCK_MODE=strict` selalu ditegakkan di produksi dan hanya gunakan file `.pt` dari sumber tepercaya dengan verifikasi SHA-256 wajib sebelum pemuatan model.

---

## 4. Rencana Aksi Prioritas

1. **Segera (Hari ini):**
   - Jalankan `bun audit fix --latest` di `frontend/` untuk menutup 19 kerentanan pada `vitest`, `tinypool`, `vite`, `esbuild`, dan `cross-spawn`.
   - Sembunyikan `details` exception pada `backend/api/core/errors.py` saat `DEBUG=False`.
2. **Jangka Pendek (Sebelum Deploy/Demo):**
   - Ubah `await image.read()` menjadi *chunked read* + validasi *magic bytes* & batas dimensi gambar di `backend/api/routers/inference.py`.
   - Tambahkan *concurrency semaphore* / *rate limiter* pada `/api/v1/inference/analyze` serta nonaktifkan `/docs` di mode `production`.
   - Ubah default `SUSHI_HOST` ke `127.0.0.1` dan tambahkan HTTP security headers.
3. **Jangka Menengah:**
   - Generate `backend/requirements.lock` dengan `pip freeze` untuk menjaga konsistensi dan keamanan *supply chain* Python.

---

## 5. Status Mitigasi (Post-Remediation)

| Item | Status | Ringkasan Implementasi |
| :--- | :---: | :--- |
| **Dependensi Frontend (`bun audit`)** | **Selesai** | `bun audit fix --latest` diterapkan; `bun audit` melaporkan **0 vulnerabilities** (293 paket). |
| **DEP-PY-01 (`requirements.lock`)** | **Selesai** | `backend/requirements.lock` dibuat (98 paket terkunci). |
| **CODE-01 (Error 500 Leakage)** | **Selesai** | `backend/api/core/errors.py` menyembunyikan `details` saat `DEBUG=False`, mencatat traceback ke logger, dan memakai status code Starlette terbaru (`413`/`422`/`401`/`429`). |
| **CODE-02 (Chunked Upload & Image Bomb)** | **Selesai** | `backend/api/routers/inference.py` & `yolo_service.py` menerapkan *chunked read* (1 MB), validasi *magic bytes* (JPEG/PNG/WebP), batas dimensi/piksel dari header sebelum `imdecode`, serta sanitasi `filename`. |
| **CODE-03 (Concurrency, Rate Limit & Docs)** | **Selesai** | `asyncio.Semaphore` (`SUSHI_INFERENCE_MAX_CONCURRENCY`), *sliding-window per-IP rate limiter* (`backend/api/core/rate_limit.py`), opsional `X-API-Key` (`SUSHI_API_KEY`), dan `/docs` & `/redoc` nonaktif saat `ENV != "development"`. |
| **CODE-04 & CODE-06 (Host, CORS & Model Lock)** | **Selesai** | Default `SUSHI_HOST=127.0.0.1`, `CORS_ORIGINS` via `SUSHI_CORS_ORIGINS`, `CORS_ALLOW_CREDENTIALS=False`, header CORS eksplisit, dan `strict` model lock wajib di non-development. |
| **CODE-05 (HTTP Security Headers)** | **Selesai** | Header `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `X-Permitted-Cross-Domain-Policies`, `Permissions-Policy`, `Cache-Control: no-store` (`/api/v1/*`), dan HSTS (saat HTTPS) di FastAPI serta `frontend/next.config.mjs`. |

