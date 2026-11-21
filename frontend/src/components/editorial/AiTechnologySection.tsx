"use client";

import React from "react";
import { Cpu, Zap, Layers, Database } from "lucide-react";
import { SectionHeading } from "@/components/editorial/SectionHeading";

export const AiTechnologySection: React.FC = () => {
  const techs = [
    {
      icon: Cpu,
      title: "YOLOv8n Single-Stage Detector",
      spec: "3.2M Parameters • FP16 CUDA",
      desc: "Model berbasis CSPDarknet dan PAN-FPN yang dioptimalkan untuk inferensi waktu-nyata berakurasi tinggi pada citra beresolusi 640x640.",
    },
    {
      icon: Layers,
      title: "Transfer Learning Dua Tahap",
      spec: "Public10 ➔ Private11",
      desc: "Tahap 1 mempelajari representasi fitur tekstur umum (seafood/nasi), dilanjutkan Tahap 2 fine-tuning pada 11 kelas hidangan restoran.",
    },
    {
      icon: Zap,
      title: "Backend FastAPI Asinkron",
      spec: "Python 3.14 • Sub-20ms Latency",
      desc: "Pipeline REST API ringan yang menangani pemrosesan OpenCV, supresi oklusi, dan serialisasi data Pydantic secara efisien.",
    },
    {
      icon: Database,
      title: "Pemetaan Gizi Kanonis",
      spec: "USDA FDC & MEXT Japan 2020",
      desc: "Menghubungkan setiap deteksi objek dengan basis data komposisi pangan tervalidasi secara deterministik tanpa rekayasa fiktif.",
    },
  ];

  return (
    <section id="ai-technology" className="space-y-10 scroll-mt-24">
      <SectionHeading
        badge="Arsitektur Teknologi"
        title="Komputasi Visi & Rekayasa Nutrisi Berkinerja Tinggi"
        description="Teknologi yang dibangun secara nyata dalam repositori untuk menjamin kecepatan, presisi deteksi, dan auditabilitas data gizi."
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {techs.map((t) => {
          const Icon = t.icon;
          return (
            <div
              key={t.title}
              className="p-5 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-3"
            >
              <div className="p-2.5 rounded-xl bg-orange-50 dark:bg-slate-800 text-[#E15B46] w-fit">
                <Icon className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-bold text-slate-900 dark:text-white text-sm">
                  {t.title}
                </h3>
                <span className="font-mono text-[10px] text-slate-400 block mt-0.5">
                  {t.spec}
                </span>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed font-normal">
                {t.desc}
              </p>
            </div>
          );
        })}
      </div>
    </section>
  );
};

