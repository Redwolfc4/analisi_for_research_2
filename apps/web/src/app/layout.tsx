import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sushi AI - Visualizer Studio & Calorie Estimator",
  description:
    "Scientific demonstration and research visualizer for hierarchical multi-stage sushi object detection (YOLOv8n E2 Stage 2) and baseline calorie estimation (B0/B1/B2).",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="id" className="dark">
      <body className="bg-slate-950 text-slate-100 antialiased selection:bg-sky-500 selection:text-white">
        {children}
      </body>
    </html>
  );
}

