"use client";

import React from "react";
import { Cpu, Zap, Layers, Database } from "lucide-react";
import { SectionHeading } from "@/components/editorial/SectionHeading";

export const AiTechnologySection: React.FC = () => {
  const techs = [
    {
      icon: Cpu,
      title: "YOLOv8n detector",
      spec: "About 3 M parameters",
      desc: "A small detector with a CSPDarknet backbone and a PAN-FPN neck. It reads images at 640 × 640 pixels.",
    },
    {
      icon: Layers,
      title: "Training",
      spec: "COCO weights, then three steps",
      desc: "The model starts from COCO weights and is trained in three steps on the sushi images. The checkpoint is chosen on the validation set.",
    },
    {
      icon: Zap,
      title: "FastAPI backend",
      spec: "Python REST API",
      desc: "A REST API that decodes the image, runs the detector, looks up the recipes and returns the result as JSON.",
    },
    {
      icon: Database,
      title: "Recipe lookup",
      spec: "16 reference recipes",
      desc: "Each class has one reference recipe with its component weights and energy values.",
    },
  ];

  return (
    <section id="ai-technology" className="space-y-10 scroll-mt-24">
      <SectionHeading
        badge="Technology"
        title="Detector, recipe table and API"
        description="The parts of the app, from the photo to the energy record."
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

