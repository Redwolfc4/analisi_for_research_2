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
            <Link href="/" className="hover:text-[#E15B46]">Home</Link>
            <span>/</span>
            <span className="text-[#E15B46] font-semibold">Terms of Service</span>
          </div>

          <SectionHeading
            badge="Terms of use"
            title="Terms of use"
            description="What the app can and cannot be used for."
          />
        </div>

        {/* Content Section */}
        <div className="space-y-8 pt-6 w-full">
          {/* Section 1: SaaS Terms */}
          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-orange-50 dark:bg-rose-950/40 text-[#E15B46] border border-[#FDBA74]/40">
                <Scale className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  1. Use of the app
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Detection and recipe energy
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              Sushi AI detects sushi pieces in a photo and estimates their recipe energy. It is a research prototype for traceable food records.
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
                  2. Not medical or dietary advice
                </h3>
                <p className="text-xs text-amber-700 dark:text-amber-400 font-medium">
                  Recipe estimates, not measurements
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              The weights and energy values are calculated from reference recipes. They are not measurements of the food in the photo. Do not use them for medical advice, dietary treatment, allergy decisions or other health decisions.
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
                  3. Limits of the detector
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Accuracy, overlap and lighting
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              The model knows 18 sushi classes. The camera angle, the lighting, overlapping pieces and the size of the pieces affect its confidence and accuracy. Results on photos unlike the training images may be wrong.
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
                  4. Software and exports
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Ownership of the software and the results
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              The interface and the software belong to their authors. You may use the exported results of your own photos.
            </p>
          </div>
        </div>
      </PageContainer>

      <SiteFooter />
    </div>
  );
}

