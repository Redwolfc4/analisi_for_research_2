import type { Metadata } from "next";
import { ThemeProvider } from "@/context/ThemeContext";
import { ScrollToTopButton } from "@/components/layout/ScrollToTopButton";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sushi AI - Visualizer Studio & Calorie Estimator",
  description:
    "Platform Computer Vision modern berbasis YOLOv8 untuk pengenalan menu sushi otomatis, dekonstruksi porsi bahan, dan estimasi kalori transparan terverifikasi standar resmi (MEXT Japan & USDA FDC).",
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
      <body className="bg-slate-50 text-slate-900 dark:bg-[#060913] dark:text-slate-100 antialiased selection:bg-[#E15B46] selection:text-white min-h-screen">
        <ThemeProvider>
          {children}
          <ScrollToTopButton />
        </ThemeProvider>
      </body>
    </html>
  );
}
