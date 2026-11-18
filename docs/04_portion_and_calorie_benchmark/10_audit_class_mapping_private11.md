# AUDIT KELAS DAN REKONSILIASI CLASS MAPPING PRIVATE11 (TAHAP 5C.1)
**Verifikasi Formal Kelas Dataset Private11, Model YOLO Detection Heads, Skema Nutrisi, dan Form Pengukuran Lapangan**

**Penelitian:** Evaluation of Image-Based Sushi Calorie Estimation Using Detection and Portion Regression  
**Dokumen:** `AUDIT_CLASS_MAPPING_PRIVATE11.md`  
**Tanggal:** 18 November 2026  
**Status:** Canonical Single Source of Truth Verified & Locked  

---

## 1. Ringkasan Eksekutif & Temuan Diskrepansi

Pada audit transisi dari Tahap 5B ke Tahap 5C, ditemukan diskrepansi kritis antara daftar kelas yang diasumsikan pada draf awal formulir/laporan lapangan dengan dataset ground truth resmi Private11 (`extracted/sushi_dua_tahap/private11/data.yaml`) serta detection head model terlatih E1 Baseline dan E2 Transfer Learning (`best.pt`).

### Akar Masalah (Root Cause)
1. **Asumsi Menu Generik vs Dataset Spesifik:** Draf awal Tahap 5C mencantumkan nama hidangan sushi standar restoran populer (seperti `salmon_nigiri`, `tuna_nigiri`, `ebi_nigiri`, `tako_nigiri`, dan `inari_sushi` polos). Nama-nama ini sebenarnya berasal dari kelas bahan dataset Public10 (`salmon`, `tuna`, `shrimp`, `octopus`, `fried_tofu_pouch`), bukan kelas hidangan Private11.
2. **Kelas Resmi yang Terlewat:** Akibat asumsi di atas, 4 kelas resmi Private11 terlewat dari rancangan form akuisisi: `kani_salad_inari`, `kappa_maki`, `tamago_kani_uramaki`, dan `tamago_maki`.
3. **Ambiguitas Semantik `gunkan_nori`:** Kelas `gunkan_nori` (Class ID 3) pada Private11 hanya memiliki 14 anotasi pada dataset asli, merepresentasikan mangkok/sabuk nori gunkan kosongan atau anotasi parsial, bukan porsi hidangan lengkap.

---

## 2. Tabel Rekonsiliasi Kelas: Draf Tahap 5C vs Private11 Aktual

Berikut adalah audit komparatif baris-demi-baris antara draf spekulatif Tahap 5C dan kelas resmi `data.yaml` Private11:

| ID | Kelas Resmi Private11 (`data.yaml` & Model Head) | Draf Tahap 5C (Lama) | Status Rekonsiliasi | Kategori Semantik | Tindakan Koreksi |
| :-: | :--- | :--- | :---: | :--- | :--- |
| **0** | `aburi_salmon_nigiri` | *(Tidak tercantum)* | **DIPULIHKAN** | Nigiri Matang | Dimasukkan ke form & skema nutrisi |
| **1** | `aburi_salmon_nigiri_mayo`| `aburi_salmon_nigiri_mayo` | **VALID** | Nigiri Saus | Dipertahankan (100% cocok) |
| **2** | `corn_mayo_gunkan` | `corn_mayo_gunkan` | **VALID** | Gunkan | Dipertahankan (100% cocok) |
| **3** | `gunkan_nori` | *(Tidak tercantum)* | **DIPULIHKAN** | Komponen/Nori | Ditandai status khusus (ambigu) |
| **4** | `kani_nigiri` | `kani_nigiri` | **VALID** | Nigiri Surimi | Dipertahankan (100% cocok) |
| **5** | `kani_salad_inari` | `inari_sushi` | **DIKOREKSI** | Inari Berisi | Nama disesuaikan ke `kani_salad_inari` |
| **6** | `kappa_maki` | *(Tidak tercantum)* | **DIPULIHKAN** | Hosomaki Timun | Dimasukkan ke form & skema nutrisi |
| **7** | `tamago_kani_uramaki` | *(Tidak tercantum)* | **DIPULIHKAN** | Uramaki Roll | Dimasukkan ke form & skema nutrisi |
| **8** | `tamago_maki` | *(Tidak tercantum)* | **DIPULIHKAN** | Hosomaki Telur | Dimasukkan ke form & skema nutrisi |
| **9** | `tamago_nigiri` | `tamago_nigiri` | **VALID** | Nigiri Telur | Dipertahankan (100% cocok) |
| **10**| `tobiko_gunkan` | `tobiko_gunkan` | **VALID** | Gunkan Telur Ikan| Dipertahankan (100% cocok) |
| — | *(Bukan kelas Private11)*| `salmon_nigiri` | **DIHAPUS** | Nigiri Mentah | Dihapus dari form (tidak ada di Private11) |
| — | *(Bukan kelas Private11)*| `tuna_nigiri` | **DIHAPUS** | Nigiri Maguro | Dihapus dari form (tidak ada di Private11) |
| — | *(Bukan kelas Private11)*| `ebi_nigiri` | **DIHAPUS** | Nigiri Udang | Dihapus dari form (tidak ada di Private11) |
| — | *(Bukan kelas Private11)*| `tako_nigiri` | **DIHAPUS** | Nigiri Gurita | Dihapus dari form (tidak ada di Private11) |

---

## 3. Investigasi Khusus Kelas `gunkan_nori`

Kelas `gunkan_nori` (ID 3) memerlukan perhatian metodologis khusus:
- **Jumlah Anotasi:** Hanya 14 bounding box pada set Private11.
- **Karakteristik Visual:** Merupakan pembungkus rumput laut (*nori wrapper*) yang membentuk dinding silinder gunkan. Pada beberapa citra, anotasi ini melingkari wadah gunkan sebelum diberi isian atau pada sudut tertentu di mana nori terdeteksi mandiri.
- **Dampak pada Regresi Berat & Kalori:** Secara fisik, berat lembaran nori gunkan hanya $1.5\text{ g} - 3.0\text{ g}$ (sekitar $5 - 10\text{ kcal}$). Jika sebuah porsi fisik hanya berupa mangkok nasi + nori kosong, beratnya berkisar $\approx 22\text{ g}$.
- **Keputusan Protokol Lapangan:** 
  1. Operator lab tidak diminta membeli "gunkan kosong", melainkan mengambil porsi `gunkan_nori` hanya jika tersedia sampel dasar nasi-nori terpisah.
  2. Bila YOLO mendeteksi `gunkan_nori` bersamaan dengan `tobiko_gunkan` atau `corn_mayo_gunkan`, modul fusi anti-double counting (`sushi_ai/evaluation/fusion.py`) akan mengabaikan kelas komponen ini agar kalori nori tidak dihitung ganda.

---

## 4. Implementasi Single Source of Truth (`sushi_ai/core/class_mapping.py`)

Untuk mencegah inkonsistensi kelas terjadi kembali di masa mendatang, seluruh pipeline kini merujuk pada satu modul kanonis:

```python
# sushi_ai/core/class_mapping.py
from sushi_ai.core.config import load_config

DEFAULT_PRIVATE11_YAML = Path("extracted/sushi_dua_tahap/private11/data.yaml")

def load_canonical_private11_mapping(yaml_path=None) -> Dict[int, str]:
    path = yaml_path or DEFAULT_PRIVATE11_YAML
    if path.exists():
        data = load_config(path)
        names = data.get("names", [])
        if isinstance(names, list) and len(names) > 0:
            return {i: str(name) for i, name in enumerate(names)}
    return {i: name for i, name in enumerate(CANONICAL_PRIVATE11_NAMES)}
```

### Verifikasi Modul Pengguna:
- **Detection Head E1 & E2:** 11 output logits (`nc: 11`). Terkonfirmasi identik dengan indeks 0–10 di atas.
- **Regresi Fitur:** `sushi_ai/portion/schema.py` mengimpor `get_canonical_private11_classes()`.
- **Skema Nutrisi USDA:** `nutrition_dataset_schema.csv` baris 12–22 memetakan tepat 11 kelas ini.
- **Quality Gate:** `sushi_ai/portion/ingestion.py` memvalidasi input `sushi_class` terhadap set kanonis ini. Bila ditemukan kelas di luar 11 kelas resmi, sistem langsung memicu **HARD FAILURE** dengan kode status `BLOCKED`.

---

## 5. Kesimpulan Audit

Class mapping proyek Sushi AI telah sepenuhnya **terkunci, terverifikasi, dan selaras 100%** antara dataset fisik, model deteksi YOLOv8n E1/E2, pustaka nutrisi USDA FDC, dan sistem proteksi *quality gate*. Tidak ada lagi kelas fiktif atau kelas hilang dalam alur kerja sistem.
