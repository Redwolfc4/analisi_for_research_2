import { NavItem, FooterSection } from "@/types";

export type { NavItem, FooterSection };

export const MAIN_NAV_ITEMS: NavItem[] = [
  { label: "Beranda", href: "/" },
  { label: "Dataset & Model", href: "/dataset-model" },
  { label: "Hasil Evaluasi", href: "/evaluation" },
  { label: "Dokumentasi & FAQ", href: "/docs" },
];

export const FOOTER_SECTIONS = [
  {
    title: "Eksplorasi Platform",
    links: [
      { label: "Beranda", href: "/" },
      { label: "Preview Deteksi Bounding Box", href: "/#preview-deteksi" },
      { label: "Alur Kerja Sistem", href: "/#how-it-works" },
      { label: "Visualizer Studio (Dashboard)", href: "/dashboard" },
    ],
  },
  {
    title: "Fitur & Kapabilitas",
    links: [
      { label: "Deteksi Multi-Objek", href: "/#preview-deteksi" },
      { label: "Dekonstruksi Komponen Porsi", href: "/#how-it-works" },
      { label: "Estimasi Gizi Deterministik", href: "/#how-it-works" },
      { label: "Studio Inferensi Langsung", href: "/dashboard" },
    ],
  },
  {
    title: "Dataset & Model",
    links: [
      { label: "Private11 (11 Kelas Piring)", href: "/dataset-model#private11" },
      { label: "Public10 (10 Topping Komponen)", href: "/dataset-model#public10" },
      { label: "Arsitektur YOLOv8n", href: "/dataset-model#arsitektur" },
      { label: "Hasil Benchmark Evaluasi", href: "/evaluation" },
    ],
  },
  {
    title: "Referensi & Bantuan",
    links: [
      { label: "USDA FoodData Central", href: "https://fdc.nal.usda.gov/" },
      { label: "MEXT Japan Standard 2020", href: "https://www.mext.go.jp/" },
      { label: "Dokumentasi Teknis & FAQ", href: "/docs" },
    ],
  },
];

