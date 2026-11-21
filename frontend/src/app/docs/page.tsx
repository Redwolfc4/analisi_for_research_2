"use client";

import React from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/SiteHeader";
import { SiteFooter } from "@/components/layout/SiteFooter";
import { PageContainer } from "@/components/layout/PageContainer";
import { SectionHeading } from "@/components/editorial/SectionHeading";
import { FAQAccordion } from "@/components/editorial/FAQAccordion";
import {
  FileText,
  Upload,
  Layers,
  Sliders,
  Download,
  Terminal,
  HelpCircle,
  ArrowRight,
  Server,
} from "lucide-react";

export default function DocsFaqPage() {
  const guideSteps = [
    {
      icon: Upload,
      title: "1. Unggah Foto Piring Sushi",
      desc: "Ambil foto piring sushi komersial dari sudut atas miring (45–60 derajat) dengan pencahayaan yang cukup. Format yang didukung: JPG, PNG, atau WebP (hingga 15 MB). Anda juga dapat memilih sampel instan di tab Dashboard.",
    },
    {
      icon: Sliders,
      title: "2. Konfigurasi Parameter Ambang Batas",
      desc: "Gunakan drawer kontrol parameter untuk menyesuaikan Confidence Threshold (default 0.25), IoU NMS Threshold (default 0.45), dan Rasio Penyerapan Gunkan Containment (default 0.40). Pilih metode kalkulasi kalori (B0, B1, atau B2).",
    },
    {
      icon: Layers,
      title: "3. Jalankan & Inspeksi Visualizer Canvas",
      desc: "Klik 'Analisis Gambar'. Model YOLOv8n akan memetakan bounding box setiap hidangan. Arahkan kursor atau klik bounding box pada canvas untuk menyorot baris resep yang sesuai di tabel rincian (sinkronisasi dua arah).",
    },
    {
      icon: Download,
      title: "4. Ekspor Data Hasil Deteksi",
      desc: "Setelah inferensi berhasil, klik tombol 'Ekspor Hasil Deteksi'. Sistem akan mengemas berkas komprehensif: JSON hasil analisis, CSV rincian deteksi per objek, dan PNG anotasi resolusi asli.",
    },
  ];

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#060913] text-slate-800 dark:text-slate-100 transition-colors font-sans antialiased">
      <SiteHeader />

      <PageContainer>
        {/* Header Breadcrumb & Title */}
        <div className="space-y-4">
          <div className="flex items-center gap-2 text-xs font-mono text-slate-500">
            <Link href="/" className="hover:text-[#E15B46]">Beranda</Link>
            <span>/</span>
            <span className="text-[#E15B46] font-semibold">Dokumentasi & FAQ</span>
          </div>

          <SectionHeading
            badge="Dokumentasi Sistem & FAQ"
            title="Panduan Penggunaan & Basis Pengetahuan Teknis"
            description="Dokumentasi komprehensif untuk pengoperasian platform, arsitektur inferensi, integrasi API, dan tanya-jawab umum mengenai layanan Sushi AI."
          />
        </div>

        {/* Step-by-Step User Guide */}
        <section className="space-y-6">
          <div className="flex items-center gap-2">
            <FileText className="w-5 h-5 text-[#E15B46]" />
            <h3 className="text-xl font-bold text-slate-900 dark:text-white">
              Panduan Langkah-demi-Langkah Penggunaan Studio
            </h3>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {guideSteps.map((step) => {
              const Icon = step.icon;
              return (
                <div
                  key={step.title}
                  className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3 shadow-subtle dark:shadow-none"
                >
                  <div className="p-2.5 rounded-xl bg-orange-50 dark:bg-slate-800 text-[#E15B46] w-fit">
                    <Icon className="w-5 h-5" />
                  </div>
                  <h4 className="font-bold text-slate-900 dark:text-white text-base">
                    {step.title}
                  </h4>
                  <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                    {step.desc}
                  </p>
                </div>
              );
            })}
          </div>
        </section>

        {/* Technical Architecture & API Specifications */}
        <section className="space-y-6">
          <div className="flex items-center gap-2">
            <Terminal className="w-5 h-5 text-[#E15B46]" />
            <h3 className="text-xl font-bold text-slate-900 dark:text-white">
              Spesifikasi Endpoint FastAPI & Kode Respons
            </h3>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5 text-xs font-mono">
            <div className="p-5 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-2">
              <span className="px-2 py-0.5 rounded bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 font-bold">
                GET /api/v1/health
              </span>
              <p className="font-sans text-slate-600 dark:text-slate-400 pt-1 leading-relaxed">
                Memeriksa kesiapan model YOLOv8n, alokasi memori CUDA GPU/CPU, dan status engine inferensi.
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-2">
              <span className="px-2 py-0.5 rounded bg-sky-100 dark:bg-sky-950 text-sky-700 dark:text-sky-400 font-bold">
                GET /api/v1/model/info
              </span>
              <p className="font-sans text-slate-600 dark:text-slate-400 pt-1 leading-relaxed">
                Mengembalikan metadata checkpoint aktif (`E2_stage2_private11/best.pt`), epoch pelatihan, dan daftar 11 kelas hidangan.
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-2">
              <span className="px-2 py-0.5 rounded bg-purple-100 dark:bg-purple-950 text-purple-700 dark:text-purple-400 font-bold">
                POST /api/v1/inference/analyze
              </span>
              <p className="font-sans text-slate-600 dark:text-slate-400 pt-1 leading-relaxed">
                Menerima citra multipart/form-data beserta parameter threshold, mengembalikan koordinat bounding box dan kalkulasi porsi B0/B1/B2.
              </p>
            </div>
          </div>
        </section>

        {/* Troubleshooting & Connection Notice */}
        <section className="p-6 rounded-3xl bg-slate-100 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-3 text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
          <div className="flex items-center gap-2 font-bold text-slate-900 dark:text-white text-sm">
            <Server className="w-4 h-4 text-[#E15B46]" />
            <span>Panduan Menjalankan Backend Lokal</span>
          </div>
          <p>
            Secara default, service backend berjalan pada host kustom <code className="font-mono text-slate-800 dark:text-slate-200">127.0.0.1:8008</code>. Jika indikator status di header menunjukkan <strong>STANDBY</strong>, jalankan backend menggunakan perintah:
          </p>
          <div className="p-3 rounded-xl bg-slate-900 text-slate-100 font-mono text-[11px] overflow-x-auto">
            <code>./backend/Env/bin/python -m uvicorn backend.api.main:app --host 127.0.0.1 --port 8008</code>
          </div>
        </section>

        {/* FAQ Section */}
        <section id="faq" className="space-y-6 pt-4 scroll-mt-24">
          <div className="flex items-center gap-2 justify-center">
            <HelpCircle className="w-5 h-5 text-[#E15B46]" />
            <h3 className="text-xl font-bold text-slate-900 dark:text-white text-center">
              Pertanyaan yang Sering Diajukan (FAQ)
            </h3>
          </div>

          <FAQAccordion />
        </section>

        {/* Bottom CTA */}
        <div className="p-8 rounded-3xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none flex flex-col sm:flex-row items-center justify-between gap-6">
          <div className="space-y-1 text-center sm:text-left">
            <h4 className="text-lg font-bold text-slate-900 dark:text-white">
              Siap Menganalisis Piring Sushi Anda?
            </h4>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Coba langsung antarmuka visualizer studio dengan sampel citra riil restoran.
            </p>
          </div>

          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-semibold bg-[#E15B46] hover:bg-[#C74431] text-white shadow-subtle shrink-0"
          >
            <span>Mulai Sekarang</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </PageContainer>

      <SiteFooter />
    </div>
  );
}
