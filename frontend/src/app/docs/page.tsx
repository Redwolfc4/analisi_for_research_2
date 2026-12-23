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
} from "lucide-react";

export default function DocsFaqPage() {
  const guideSteps = [
    {
      icon: Upload,
      title: "1. Upload a photo of the plate",
      desc: "Take the photo at an angle of 45 to 60 degrees with enough light. JPG, PNG and WebP files up to 10 MB are accepted. The Dashboard tab also has sample plates.",
    },
    {
      icon: Sliders,
      title: "2. Set the parameters",
      desc: "The Settings page has the confidence threshold (default 0.30), the NMS IoU threshold (default 0.55) and the energy estimator (B1 or B2). New values apply to the next photo you upload.",
    },
    {
      icon: Layers,
      title: "3. Check the boxes",
      desc: "The analysis starts when the photo is uploaded. The model draws a box around each piece. Hover over a box or click it to highlight its row in the results table, and the other way round.",
    },
    {
      icon: Download,
      title: "4. Export the results",
      desc: "After the analysis, select Export results. The package contains the JSON result, a CSV with one row per detection, the annotated image and a manifest with SHA-256 checksums.",
    },
  ];

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#060913] text-slate-800 dark:text-slate-100 transition-colors font-sans antialiased">
      <SiteHeader />

      <PageContainer>
        {/* Header Breadcrumb & Title */}
        <div className="space-y-4">
          <div className="flex items-center gap-2 text-xs font-mono text-slate-500">
            <Link href="/" className="hover:text-[#E15B46]">Home</Link>
            <span>/</span>
            <span className="text-[#E15B46] font-semibold">Documentation and FAQ</span>
          </div>

          <SectionHeading
            badge="Documentation and FAQ"
            title="User guide"
            description="How to use the studio, the API endpoints and answers to common questions."
          />
        </div>

        {/* Step-by-Step User Guide */}
        <section className="space-y-6">
          <div className="flex items-center gap-2">
            <FileText className="w-5 h-5 text-[#E15B46]" />
            <h3 className="text-xl font-bold text-slate-900 dark:text-white">
              Using the studio step by step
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
              FastAPI endpoints
            </h3>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5 text-xs font-mono">
            <div className="p-5 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-2">
              <span className="px-2 py-0.5 rounded bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 font-bold">
                GET /api/v1/health
              </span>
              <p className="font-sans text-slate-600 dark:text-slate-400 pt-1 leading-relaxed">
                Reports whether the model is loaded, the device in use and the engine status.
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-2">
              <span className="px-2 py-0.5 rounded bg-sky-100 dark:bg-sky-950 text-sky-700 dark:text-sky-400 font-bold">
                GET /api/v1/model/info
              </span>
              <p className="font-sans text-slate-600 dark:text-slate-400 pt-1 leading-relaxed">
                Returns the active checkpoint, its SHA-256 checksum, the training epochs and the 18 class names.
              </p>
            </div>

            <div className="p-5 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-2">
              <span className="px-2 py-0.5 rounded bg-purple-100 dark:bg-purple-950 text-purple-700 dark:text-purple-400 font-bold">
                POST /api/v1/inference/analyze
              </span>
              <p className="font-sans text-slate-600 dark:text-slate-400 pt-1 leading-relaxed">
                Takes an image as multipart form data with the thresholds. Returns the bounding boxes, the class counts and the B1 and B2 energy estimates.
              </p>
            </div>
          </div>
        </section>

        {/* FAQ Section */}
        <section id="faq" className="space-y-6 pt-4 scroll-mt-24">
          <div className="flex items-center gap-2 justify-center">
            <HelpCircle className="w-5 h-5 text-[#E15B46]" />
            <h3 className="text-xl font-bold text-slate-900 dark:text-white text-center">
              Frequently asked questions
            </h3>
          </div>

          <FAQAccordion />
        </section>

        {/* Bottom CTA */}
        <div className="p-8 rounded-3xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none flex flex-col sm:flex-row items-center justify-between gap-6">
          <div className="space-y-1 text-center sm:text-left">
            <h4 className="text-lg font-bold text-slate-900 dark:text-white">
              Ready to analyze a sushi plate?
            </h4>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Open the studio and start with a sample photo.
            </p>
          </div>

          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-semibold bg-[#E15B46] hover:bg-[#C74431] text-white shadow-subtle shrink-0"
          >
            <span>Start now</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </PageContainer>

      <SiteFooter />
    </div>
  );
}
