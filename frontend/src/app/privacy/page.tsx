"use client";

import React from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/SiteHeader";
import { SiteFooter } from "@/components/layout/SiteFooter";
import { PageContainer } from "@/components/layout/PageContainer";
import { SectionHeading } from "@/components/editorial/SectionHeading";
import { ShieldCheck, Lock, Database } from "lucide-react";

export default function PrivacyPolicyPage() {
  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#060913] text-slate-800 dark:text-slate-100 transition-colors font-sans antialiased">
      <SiteHeader />

      <PageContainer>
        {/* Breadcrumb */}
        <div className="space-y-4">
          <div className="flex items-center gap-2 text-xs font-mono text-slate-500">
            <Link href="/" className="hover:text-[#E15B46]">Beranda</Link>
            <span>/</span>
            <span className="text-[#E15B46] font-semibold">Privacy Policy</span>
          </div>

          <SectionHeading
            badge="Privasi & Keamanan Data"
            title="Kebijakan Privasi (Privacy Policy)"
            description="Komitmen kami terhadap perlindungan data pengguna, keamanan privasi, dan transparansi pemrosesan inferensi visi komputer."
          />
        </div>

        {/* Content Section */}
        <div className="space-y-8 pt-6 max-w-4xl">
          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-orange-50 dark:bg-rose-950/40 text-[#E15B46] border border-[#FDBA74]/40">
                <ShieldCheck className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  1. Prinsip Pemrosesan Citra
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Data visual diproses secara langsung untuk inferensi model
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Citra piring sushi yang diunggah oleh pengguna ke Sushi AI Platform diproses secara ephemeral (dalam memori kerja) oleh mesin inferensi FastAPI. Sistem tidak menyimpan citra pengguna ke basis data publik tanpa persetujuan eksplisit, serta tidak menggunakan data foto pribadi pengguna untuk tujuan pelatihan ulang (retraining) model komersial pihak ketiga.
            </p>
          </div>

          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 border border-emerald-300 dark:border-emerald-800">
                <Lock className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  2. Nol Pelacak Pribadi & Kuki Pihak Ketiga
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Tanpa telemetri identitas pribadi pengguna
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Situs ini tidak menggunakan pelacak kuki pihak ketiga (third-party tracking cookies) untuk penargetan iklan maupun monetisasi profil pengguna. Penyimpanan lokal (localStorage) hanya dimanfaatkan untuk preferensi antarmuka pengguna seperti mode visual (tema Terang/Gelap).
            </p>
          </div>

          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-blue-50 dark:bg-blue-950/40 text-blue-600 border border-blue-300 dark:border-blue-800">
                <Database className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  3. Transparansi Data Nutrisi
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Sumber rujukan ilmiah berlisensi publik
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Semua nilai makronutrisi dan kepadatan energi berasal dari repositori terbuka resmi pemerintah: MEXT Standard Tables of Food Composition in Japan (2020) dan USDA FoodData Central (FDC). Kode konversi, penimbangan komponen B2, dan koefisien elastisitas dapat diakses secara transparan melalui modul platform dan berkas manifest terverifikasi SHA-256.
            </p>
          </div>
        </div>
      </PageContainer>

      <SiteFooter />
    </div>
  );
}
