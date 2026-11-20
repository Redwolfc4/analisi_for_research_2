import type { Metadata } from "next";
import { ThemeProvider } from "@/context/ThemeContext";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sushi AI - Visualizer Studio & Calorie Estimator",
  description:
    "Scientific demonstration and research platform for hierarchical multi-stage sushi object detection (YOLOv8n E2 Stage 2) and baseline calorie estimation (B0/B1/B2).",
  icons: {
    icon: "/images/sushi-logo.svg",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="id" suppressHydrationWarning>
      <body className="bg-slate-50 text-slate-900 dark:bg-[#0b0f19] dark:text-slate-100 antialiased selection:bg-[#E15B46] selection:text-white min-h-screen">
        <ThemeProvider>{children}</ThemeProvider>
      </body>
    </html>
  );
}
