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
            <Link href="/" className="hover:text-[#E15B46]">Home</Link>
            <span>/</span>
            <span className="text-[#E15B46] font-semibold">Privacy Policy</span>
          </div>

          <SectionHeading
            badge="Privacy and data"
            title="Privacy policy"
            description="How the app handles the photos you upload."
          />
        </div>

        {/* Content Section */}
        <div className="space-y-8 pt-6 w-full">
          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-orange-50 dark:bg-rose-950/40 text-[#E15B46] border border-[#FDBA74]/40">
                <ShieldCheck className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  1. How photos are processed
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Photos are used for the analysis you request
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              The FastAPI backend processes an uploaded photo in memory. The app does not add the photo to a public database and does not use it to train the model.
            </p>
          </div>

          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 border border-emerald-300 dark:border-emerald-800">
                <Lock className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  2. No third-party tracking
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  No tracking of your identity
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              The app uses no third-party tracking cookies. The browser stores only your interface preferences, such as the light or dark theme.
            </p>
          </div>

          <div className="p-6 sm:p-8 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-xl bg-blue-50 dark:bg-blue-950/40 text-blue-600 border border-blue-300 dark:border-blue-800">
                <Database className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900 dark:text-white">
                  3. Energy data
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Published reference data
                </p>
              </div>
            </div>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
              The energy per 100 g comes from two published food composition databases, described by Fukagawa et al. (2022) and Watanabe and Kawai (2018). Each export contains the reference codes and SHA-256 checksums.
            </p>
          </div>
        </div>
      </PageContainer>

      <SiteFooter />
    </div>
  );
}
