# 🧪 RENCANA PENGUJIAN APLIKASI WEB SUSHI AI — TAHAP 5H

**Proyek:** Evaluasi Estimasi Kalori Sushi Berbasis Citra Menggunakan Deteksi Objek Hierarkis & Regresi Porsi  
**Dokumen:** Spesifikasi Rencana Pengujian Backend, Frontend, End-to-End, & Validasi Ilmiah  
**Tanggal:** 19 November 2026  
**Penulis:** Senior Quality Assurance & Scientific Software Researcher (Rinna-chan)  
**Target Publikasi:** Jurnal JOUTICA (SINTA)  

---

## 1. Piramida & Strategi Pengujian Perangkat Lunak

Pengujian aplikasi Sushi AI dirancang mengikuti piramida pengujian perangkat lunak ilmiah (*Scientific Software Testing Pyramid*):

```mermaid
flowchart TD
    subgraph Pyramid ["Piramida Pengujian Sushi AI"]
        E2E["3. End-to-End Testing (Playwright Browser)<br/>Alur Lengkap: Unggah -> Deteksi -> Kalori -> Ekspor"]
        INT["2. Integration & API Contract Testing (Pytest + HTTPX)<br/>Validasi Endpoint FastAPI, Serialisasi Pydantic, & Mock File"]
        UNIT["1. Unit Testing (Python Unittest & Vitest)<br/>Matematika BBox, Status Tracking, Formatters, & 49 Tests Repositori"]
    end
    
    UNIT --> INT
    INT --> E2E
```

> [!IMPORTANT]
> **Batasan Ilmiah Pengujian:**  
> Pengujian perangkat lunak ini bertindak sebagai **verifikasi kelaikan sistem komputasional (*computational software integrity*)**, BUKAN pembuktian akurasi kalori empiris terhadap tubuh manusia. Dilarang mengklaim kelulusan tes aplikasi sebagai pembuktian nilai MAE/RMSE kalori nyata tanpa adanya ground truth penimbangan laboratorium fisik (Tahap 5C).

---

## 2. Pengujian Backend API (`apps/api`) via Pytest & HTTPX

Pengujian backend dilakukan menggunakan `pytest` dan `httpx.AsyncClient` yang beroperasi langsung terhadap aplikasi FastAPI tanpa memerlukan server eksternal hidup:

### 2.1 Matriks Kasus Uji Backend
| Kategori Pengujian | ID Kasus Uji | Deskripsi Skenario Uji | Kriteria Keberhasilan (Pass Criteria) |
|---|:---:|---|---|
| **Kontrak & Skema API** | `TEST_API_01` | `GET /api/v1/health` | Status 200 OK, mengembalikan status engine `READY`, CUDA/CPU info, dan timestamp ISO. |
| | `TEST_API_02` | `GET /api/v1/models/info` | Status 200 OK, checkpoint `runs/sushi/E2_stage2_private11/weights/best.pt`, mAP50 96.28%. |
| | `TEST_API_03` | `GET /api/v1/nutrition/classes` | Status 200 OK, memuat tepat 11 kelas Private11 dengan rincian FDC/MEXT ID. |
| **Validasi Input Citra** | `TEST_API_04` | Upload berkas non-citra (misal berkas `.txt` atau `.pdf`) | Status 400 Bad Request, pesan error jelas: `Invalid image format`. |
| | `TEST_API_05` | Upload berkas citra rusak (*corrupted byte stream*) | Status 422 Unprocessable Entity, error decode OpenCV ditangani dengan anggun. |
| | `TEST_API_06` | Upload berkas citra melebihi batas ukuran ($> 10\text{ MB}$) | Status 413 Payload Too Large. |
| **Integrasi Model E2 & B2** | `TEST_API_07` | Inferensi piring uji kanonis `..._0344.jpg` | Status 200 OK, mendeteksi tepat 7 objek sushi, total berat 194.0g, energi 274.89 kcal. |
| | `TEST_API_08` | Parameter out-of-bounds ($\tau_{\text{conf}} = 1.5$) | Status 422 Validation Error dari Pydantic validator. |
| **Supresi Komponen** | `TEST_API_09` | Deteksi `gunkan_nori` tumpang tindih | `excluded_from_total = true`, `suppression_reason = "SUBSUMED_INTO_GUNKAN_DISH"`. |
| **Status Tracking Ilmiah** | `TEST_API_10` | Verifikasi status pelacakan 3 dimensi | `execution_status = "SUCCESS"`, `estimate_type = "RECIPE_DERIVED_PROXY"`, `empirical_validation_status = "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH"`. |

---

## 3. Pengujian Komponen Frontend (`apps/web`) via Vitest & RTL

Pengujian frontend menguji fungsi komponen antarmuka secara independen (*isolated component testing*):

### 3.1 Matriks Kasus Uji Frontend
1. **`ImageDropzone.test.tsx`:**
   - Memastikan state awal menampilkan pesan ajakan seret-dan-lepas.
   - Memastikan file bertipe `.png` dan `.jpg` diterima, sedangkan `.exe` ditolak secara visual.
   - Memvalidasi pembatasan ukuran berkas ($10\text{ MB}$).
2. **`SushiCanvasVisualizer.test.tsx`:**
   - Memastikan bounding box dirender dengan rumus penskalaan matematis yang tepat saat ukuran kontainer berubah (*mock resize observer*).
   - Memastikan warna tepi (*stroke*) bounding box sesuai dengan palet warna kanonis kelas.
   - Memastikan event hover pada bounding box memicu callback sinkronisasi baris tabel.
3. **`PlateSummaryCard.test.tsx`:**
   - Memastikan total kalori, gramasi, dan potong sushi ditampilkan sesuai payload JSON.
   - Memastikan badge status `RECIPE_DERIVED_PROXY` berlatar belakang amber/netral dan mudah dibaca.
4. **`BaselineComparisonCard.test.tsx`:**
   - Memastikan baseline B0 menampilkan badge `REFERENCE_UNAVAILABLE` saat data survei tidak lengkap.
   - Memastikan baseline B1 menampilkan anotasi ketergantungan `DERIVED_FROM_B2`.
5. **`ExportButtonGroup.test.tsx`:**
   - Memastikan klik tombol unduh CSV menghasilkan berkas CSV dengan 19 kolom lengkap.
   - Memastikan klik unduh JSON menghasilkan berkas JSON dengan metadata inferensi yang valid.

---

## 4. Pengujian End-to-End (E2E) via Playwright

Pengujian E2E mengotomatisasi browser nyata (*headless Chromium*) untuk memverifikasi alur kerja pengguna dari awal hingga akhir:

### 4.1 Skenario Pengujian Alur Penuh (Golden E2E Flow)
```mermaid
sequenceDiagram
    participant P as Playwright Test Runner
    participant Browser as Chromium Browser
    participant API as FastAPI Backend

    P->>Browser: Buka halaman http://localhost:3000/
    Browser-->>P: Halaman termuat (Banner Disclaimer Ilmiah terlihat)
    P->>Browser: Unggah citra uji 'private__WIN_..._0344.jpg' ke Dropzone
    Browser->>API: POST /api/v1/predict
    API-->>Browser: JSON Output (7 Objek, 274.89 kcal)
    Browser-->>P: Kanvas BBox ter-render, Tabel ringkasan terisi
    P->>Browser: Verifikasi teks 'Total: 274.89 kcal' dan '7 Pieces'
    P->>Browser: Gerakkan slider tau_conf dari 0.25 ke 0.50
    Browser->>API: POST /api/v1/predict (tau_conf=0.50)
    API-->>Browser: JSON Output (Tetap 7 Objek, Plateau Stabil)
    Browser-->>P: Tampilan terbarukan tanpa reload halaman
    P->>Browser: Klik tombol 'Unduh CSV'
    Browser-->>P: Berkas CSV diterima dan divalidasi header 19 kolomnya
```

### 4.2 Kriteria Evaluasi Otomasi E2E
- Waktu eksekusi flow pengujian $< 15\text{ detik}$.
- Tidak ada error pada konsol browser (*zero unhandled runtime exceptions*).
- Responsifitas visual teruji pada resolusi Desktop ($1920 \times 1080$), Tablet ($768 \times 1024$), dan Mobile ($375 \times 812$).

---

## 5. Metrik Kesiapan Produksi & Acceptance Criteria

Sistem aplikasi web dinyatakan siap digunakan untuk demonstrasi ilmiah dan evaluasi naskah JOUTICA jika memenuhi kriteria:

1. **Test Coverage:**
   - Backend unit & integration test coverage $\ge 90\%$.
   - Frontend core components test coverage $\ge 85\%$.
   - Seluruh 49 unit test repositori ML eksisting tetap 100% lulus.
2. **Keterlacakan Reproduksibilitas (*Reproducibility*):**
   - Setiap hasil ekspor CSV/JSON menyertakan hash model checkpoint, konfigurasi parameter threshold, dan stempel waktu pengujian.
3. **Pengamanan Ilmiah (*Scientific Guardrail*):**
   - Tidak ada satu pun teks pada antarmuka yang mengklaim akurasi kalori tubuh manusia sebelum dilakukan penimbangan laboratorium fisik pada Tahap 5C.

