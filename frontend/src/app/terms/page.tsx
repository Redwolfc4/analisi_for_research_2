"use client";

import React from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/SiteHeader";
import { SiteFooter } from "@/components/layout/SiteFooter";
import { PageContainer } from "@/components/layout/PageContainer";
import { SectionHeading } from "@/components/editorial/SectionHeading";
import { Scale, AlertTriangle, Cpu, BookOpen } from "lucide-react";

export default function TermsOfServicePage() {
  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#060913] text-slate-800 dark:text-slate-100 transition-colors font-sans antialiased">
      <SiteHeader />

      <PageContainer>
        {/* Breadcrumb */}
        <div className="space-y-4">
          <div className="flex items-center gap-2 text-xs font-mono text-slate-500">
            <Link href="/" className="hover:text-[#E15B46]">Beranda</Link>
            <span>/</span>
            <span className="text-[#E15B46] font-semibold">Terms of Service</span>
          </div>

          <SectionHeading
            badge="Ketentuan Layanan"
            title="Syarat & Ketentuan (Terms of Service)"
            description="Panduan penggunaan platform, batasan tanggung jawab komputasi visi, dan ketentuan lisensi layanan Sushi AI."
          />
        </div>

        {/* Content Section */}
        <div className="space-y-8 pt-6 max-w-4xl">
          {/* Section 1: SaaS Terms */}
          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-orange-50 dark:bg-rose-950/40 text-[#E15B46] border border-[#FDBA74]/40">
                <Scale className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  1. Ketentuan Penggunaan Layanan SaaS
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Akses platform komputasi visi & analisis nutrisi
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Platform Sushi AI menyediakan teknologi Computer Vision cerdas untuk mendeteksi hidangan sushi komersial dan menyajikan estimasi nutrisi deterministik secara instan. Layanan ini dapat diakses untuk evaluasi pribadi, operasional bisnis kuliner, dan integrasi antarmuka digital.
            </p>
          </div>

          {/* Section 2: Non-Medical Disclaimer */}
          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-amber-200/80 dark:border-amber-900/40 bg-amber-50/20 dark:bg-amber-950/10 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-amber-100 dark:bg-amber-900/40 text-amber-700 dark:text-amber-400 border border-amber-300 dark:border-amber-800">
                <AlertTriangle className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  2. Batasan Tanggung Jawab Medis & Nutrisi
                </h3>
                <p className="text-xs text-amber-700 dark:text-amber-400 font-medium">
                  Pendekatan komputasi empiris — bukan saran medis klinis
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Estimasi berat gramatur, kalori (kcal), dan rasio makronutrisi (protein, karbohidrat, lemak) yang dihasilkan oleh sistem merupakan estimasi matematis berbasis computer vision (bounding box proxy) dan basis data rujukan kanonis. Hasil estimasi tidak dapat dijadikan sebagai substitusi saran medis profesional, diagnosis dietetik klinis, penanganan alergi makanan berat, atau keputusan medis terkait kesehatan individu.
            </p>
          </div>

          {/* Section 3: Computational Model Bounds */}
          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-blue-50 dark:bg-blue-950/40 text-blue-600 border border-blue-300 dark:border-blue-800">
                <Cpu className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  3. Karakteristik & Batasan Model YOLOv8n E2
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Transparansi akurasi, oklusi, dan variasi pencahayaan
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Model deteksi dilatih secara spesifik pada varian sushi terdefinisi (seperti salmon roll, tuna nigiri, maki, tamago, dsb.). Tingkat keyakinan (confidence score) dan akurasi segmentasi kotak deteksi dipengaruhi oleh sudut pengambilan foto, pencahayaan, tumpang tindih objek (oklusi paruh), serta rasio skala piring referensi. Tim peneliti tidak menjamin akurasi mutlak 100% pada citra di luar domain pelatihan.
            </p>
          </div>

          {/* Section 4: IP & SaaS Usage */}
          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 border border-emerald-300 dark:border-emerald-800">
                <BookOpen className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  4. Hak Kekayaan Intelektual & Layanan Digital
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Kepemilikan aset perangkat lunak dan data analisis
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Seluruh hak cipta arsitektur visual, desain antarmuka, dan pipeline integrasi model Sushi AI dilindungi undang-undang. Pengguna berhak mengunduh dan memanfaatkan laporan ekspor nutrisi untuk kebutuhan operasional pribadi maupun bisnis sesuai paket penggunaan.
            </p>
          </div>
        </div>
      </PageContainer>

      <SiteFooter />
    </div>
  );
}

