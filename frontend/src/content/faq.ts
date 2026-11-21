export interface FAQItem {
  question: string;
  answer: string;
  category: "Umum" | "Kalkulasi Gizi" | "AI & Model" | "Teknis";
}

export const FAQ_LIST: FAQItem[] = [
  {
    category: "Umum",
    question: "Apa itu Sushi AI Visualizer Studio?",
    answer:
      "Sushi AI Visualizer Studio adalah sistem komputasi visi pintar berbasis YOLOv8n yang dirancang untuk mendeteksi objek sushi piring secara otomatis, mengisolasi komponen penyusunnya (shari, topping, nori), dan menghitung estimasi gizi berdasarkan data komposisi bahan baku resmi.",
  },
  {
    category: "AI & Model",
    question: "Bagaimana cara model mendeteksi sushi bertingkat?",
    answer:
      "Sistem menggunakan model YOLOv8n yang telah melalui transfer learning dua tahap: Stage 1 pretraining pada Public10 (fitur bahan/topping dasar) dan Stage 2 fine-tuning pada Private11 (hidangan komersial piring restoran). Sistem mendeteksi bounding box, mengklasifikasikan kelas hidangan, dan menerapkan algoritma supresi rasio containment untuk menghindari double-counting komponen.",
  },
  {
    category: "Kalkulasi Gizi",
    question: "Apakah hasil estimasi kalori dan berat merupakan hasil timbangan nyata?",
    answer:
      "Estimasi kalori dan nutrisi dihitung secara deterministik menggunakan rujukan data komposisi makanan resmi (USDA FoodData Central dan MEXT Japan Standard Tables) berdasarkan proksi resep piring terverifikasi.",
  },
  {
    category: "Kalkulasi Gizi",
    question: "Apa perbedaan antara Baseline B0, B1, dan B2?",
    answer:
      "B0 adalah survei langsung per potong hidangan utuh (USDA FNDDS). B1 adalah perkalian bobot referensi hidangan dengan densitas kalori komposit (kcal/100g). B2 adalah rekomendasi utama kami: penjumlahan deterministik dari setiap dekonstruksi bahan (Shari + Topping + Nori + Saus).",
  },
  {
    category: "AI & Model",
    question: "Mengapa confidence score bisa berbeda-beda pada setiap objek?",
    answer:
      "Confidence score mencerminkan kepastian probabilitas model terhadap fitur visual yang terdeteksi. Variasi sudut pandang, pencahayaan restoran, oklusi antar-potong sushi, atau pantulan saus dapat memengaruhi kepastian deteksi fitur.",
  },
  {
    category: "Teknis",
    question: "Apa yang terjadi jika backend FastAPI dalam status Standby / Offline?",
    answer:
      "Jika backend offline, visualizer studio akan menampilkan indikator OFFLINE di header. Pengguna tetap dapat mengeksplorasi antarmuka dan dataset, namun permintaan inferensi baru akan menampilkan pesan kesalahan yang ramah hingga service backend dijalankan kembali.",
  },
  {
    category: "Teknis",
    question: "Bagaimana cara membaca hasil bundel ekspor data?",
    answer:
      "Fitur 'Ekspor Hasil Deteksi' menghasilkan berkas lengkap: 1) JSON data komprehensif, 2) CSV rincian deteksi per objek, 3) PNG citra piring beranotasi resolusi asli, dan 4) manifest integritas dengan hash SHA-256 independen untuk verifikasi data.",
  },
  {
    category: "Umum",
    question: "Format gambar apa saja yang didukung untuk analisis?",
    answer:
      "Sistem mendukung gambar berformat JPEG (.jpg, .jpeg), PNG (.png), dan WebP (.webp) dengan ukuran maksimal hingga 15 MB per berkas.",
  },
  {
    category: "AI & Model",
    question: "Berapa lama waktu yang dibutuhkan untuk menganalisis satu foto piring?",
    answer:
      "Pada perangkat GPU NVIDIA (CUDA), waktu komputasi inferensi model YOLOv8n rata-rata hanya 6.94 ms. Total waktu respons end-to-end melalui soket HTTP lokal umumnya berada di kisaran 15–25 ms.",
  },
  {
    category: "Kalkulasi Gizi",
    question: "Mengapa komponen nori (gunkan_nori) terkadang diberi label [Subsumed]?",
    answer:
      "Ketika komponen rumput laut nori terdeteksi berada di dalam batas geometri hidangan gunkan (seperti tobiko_gunkan), algoritma penyerapan heuristik otomatis menandainya sebagai 'Subsumed' agar kalorinya tidak dihitung dua kali.",
  },
];

