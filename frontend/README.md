# 🎨 Sushi AI — Frontend Visualizer Studio & Editorial Web App

Frontend **Sushi AI** dibangun menggunakan **Next.js 16** (App Router), **React 19**, **TypeScript**, **Tailwind CSS**, dan **Zustand** di atas runtime **Bun**. Aplikasi ini menyediakan antarmuka publik editorial serta **Visualizer Studio** interaktif yang terhubung langsung ke API FastAPI (`E11_B_hard_negative_200`).

---

## ✨ Fitur Utama

1. **Interactive Visualizer Studio (`/dashboard`):**
   - **Dashboard View:** Ringkasan metrik model aktif, status kesehatan backend (`GET /api/v1/health` & `GET /api/v1/model/info`), serta galeri sampel uji instan.
   - **Analysis View:** Kanvas deteksi objek YOLOv8n responsif dengan *bounding box scaling* presisi, sinkronisasi sorotan dua arah antara kanvas dan tabel dekonstruksi komponen, ringkasan per kategori (`category_summary`), serta perbandingan metode kalori `B0` / `B1` / `B2`.
   - **Train Data View:** Eksplorasi resep kanonis dan dekomposisi bahan baku (*shari*, *topping*, *nori*, *saus*) berbasis referensi USDA FDC & MEXT Japan.
   - **Settings View:** Konfigurasi `conf_thresh`, `iou_thresh`, `containment_thresh`, pemilihan baseline (`B0`/`B1`/`B2`), dan toggle *Autonomous Adaptive AI Mode*.
2. **Scientific Export Suite:** Ekspor hasil analisis ke **JSON** terstruktur, **CSV** per deteksi, **PNG** beranotasi resolusi penuh, serta **`manifest.json`** lengkap dengan `checkpoint_sha256` dan metadata model aktif.
3. **Halaman Editorial & Dokumentasi:**
   - `/` — Halaman utama, alur kerja sistem, galeri kelas sushi, dan pratinjau deteksi interaktif.
   - `/dataset-model` — Eksplorasi kelas hidangan, komponen, dan arsitektur model.
   - `/evaluation` — Visualisasi kurva evaluasi, confusion matrix, dan perbandingan eksperimen.
   - `/docs` — Panduan langkah-demi-langkah Studio, spesifikasi endpoint FastAPI, dan FAQ.
   - `/privacy` & `/terms` — Kebijakan privasi dan ketentuan penggunaan aplikasi.
4. **Hardening Keamanan HTTP:** `next.config.mjs` menerapkan header keamanan (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, dan `Content-Security-Policy`).

---

## 🗂️ Struktur Direktori `frontend/`

```text
frontend/
├── public/                             # Aset statis, gambar sampel, & plot evaluasi
├── src/
│   ├── app/                            # Next.js App Router (/, /dashboard, /dataset-model, /evaluation, /docs, /privacy, /terms)
│   ├── views/                          # DashboardView, AnalysisView, TrainDataView, SettingsView
│   ├── components/
│   │   ├── common/                     # Komponen utilitas bersama
│   │   ├── controls/                   # Kontrol parameter & upload gambar
│   │   ├── editorial/                  # HeroSection, DatasetGallery, InteractiveDetectionPreview, FAQAccordion
│   │   ├── export/                     # Modal & aksi ekspor hasil ilmiah
│   │   ├── layout/                     # SiteHeader, SiteFooter, Header, Sidebar, Logo, PageContainer, ViewHeader
│   │   ├── plate/                      # Ringkasan piring & kategori hidangan
│   │   ├── recipe/                     # Modal detail & dekonstruksi resep
│   │   ├── scientific/                 # ScientificDiagnosticsPanel (provenans & SHA-256 model aktif)
│   │   ├── ui/                         # Primitif UI (Card, Badge, Tooltip, dll.)
│   │   └── visualizer/                 # Kanvas visualisasi bounding box interaktif
│   ├── content/                        # Konten statis navigasi, dataset, & evaluasi
│   ├── context/                        # ThemeContext (Light / Dark mode)
│   ├── data/                           # Data sampel & resep sushi lokal
│   ├── hooks/                          # useBackendMetadata & useSushiInference
│   ├── lib/                            # api-client.ts, coordinate-math.ts, export/*
│   ├── stores/                         # Zustand store (useStudioStore.ts)
│   └── types/                          # Definisi tipe TypeScript (api, components, export)
├── tests/
│   ├── *.test.ts                       # 8 file unit test Vitest (48 tests)
│   └── e2e/                            # 3 file Playwright E2E specs
├── next.config.mjs                     # Konfigurasi Next.js & security headers
├── vitest.config.ts & playwright.config.ts
└── package.json & bun.lock             # Konfigurasi proyek & lockfile Bun
```

---

## 🛠️ Tech Stack

- **Framework:** Next.js `^16.4.6` & React `^19.3.1`
- **Language:** TypeScript `^5.7.2`
- **Styling:** Tailwind CSS `^3.4.17` & `lucide-react`
- **State Management:** Zustand `^5.1.0`
- **Runtime & Package Manager:** Bun (`bun install`, `bun run ...`)
- **Testing:** Vitest `^4.1.11` & Playwright `^1.65.1`

---

## ⚙️ Variabel Lingkungan (`frontend/.env.local` / `frontend/.env`)

Lihat contoh konfigurasi pada [`frontend/.env.example`](.env.example). Secara default `api-client.ts` mengarah ke backend lokal di port `8008`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8008/api/v1
```

---

## 🚀 Perintah Pengembangan & Quality Gates

Pastikan Backend FastAPI sudah berjalan di `http://127.0.0.1:8008` sebelum menjalankan inferensi langsung atau E2E test.

```bash
cd frontend

# 1. Instalasi dependensi dengan Bun
bun install

# 2. Menjalankan dev server (http://localhost:3002)
bun run dev

# 3. Menjalankan unit tests (48 tests via Vitest)
bun run test

# 4. Pengecekan tipe TypeScript
bun run typecheck

# 5. Linting ESLint
bun run lint

# 6. Build produksi Next.js
bun run build

# 7. Menjalankan server produksi (port 3002)
bun run start

# 8. Menjalankan Playwright E2E tests
bun run test:e2e
```

