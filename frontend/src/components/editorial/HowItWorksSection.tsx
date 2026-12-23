"use client";

import React from "react";
import { Upload, Eye, Layers, Scale, Flame, ArrowRight } from "lucide-react";
import { SectionHeading } from "@/components/editorial/SectionHeading";

export const HowItWorksSection: React.FC = () => {
  const steps = [
    {
      num: "01",
      icon: Upload,
      title: "Upload a photo",
      desc: "Take a photo of the plate at an angle of 45 to 60 degrees. JPG, PNG and WebP files up to 10 MB are accepted.",
    },
    {
      num: "02",
      icon: Eye,
      title: "Detect the pieces",
      desc: "YOLOv8n predicts a box, a class and a confidence score for each piece.",
    },
    {
      num: "03",
      icon: Layers,
      title: "Filter the boxes",
      desc: "Predictions below the confidence threshold are dropped. Non-maximum suppression removes duplicate boxes.",
    },
    {
      num: "04",
      icon: Scale,
      title: "Recipe",
      desc: "Each remaining piece is linked to the reference recipe of its class.",
    },
    {
      num: "05",
      icon: Flame,
      title: "Add up the energy",
      desc: "The energy of the components is summed for each piece and for the plate.",
    },
  ];

  return (
    <section id="how-it-works" className="space-y-10 scroll-mt-24">
      <SectionHeading
        badge="How it works"
        title="From the photo to the energy record"
        description="Five steps. Every value in the result can be traced to a detection and a recipe."
      />

      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4">
        {steps.map((s, idx) => {
          const Icon = s.icon;
          return (
            <div
              key={s.num}
              className="relative p-5 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-3 transition-all hover:border-[#E15B46]/40 group"
            >
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs font-bold text-slate-400 group-hover:text-[#E15B46] transition-colors">
                  {s.num}
                </span>
                <div className="p-2 rounded-xl bg-orange-50 dark:bg-slate-800 text-[#E15B46]">
                  <Icon className="w-4 h-4" />
                </div>
              </div>

              <h3 className="font-bold text-slate-900 dark:text-white text-sm">
                {s.title}
              </h3>

              <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed font-normal">
                {s.desc}
              </p>

              {idx < steps.length - 1 && (
                <div className="hidden lg:block absolute -right-2 top-1/2 -translate-y-1/2 z-10 text-slate-300 dark:text-slate-700 pointer-events-none">
                  <ArrowRight className="w-4 h-4" />
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
};

