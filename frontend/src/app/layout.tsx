import type { Metadata } from "next";
import { ThemeProvider } from "@/context/ThemeContext";
import { ScrollToTopButton } from "@/components/layout/ScrollToTopButton";
import "./globals.css";

export const metadata: Metadata = {
  title: "Sushi AI: sushi detection and recipe energy",
  description:
    "Sushi AI detects sushi pieces with YOLOv8n and estimates the recipe energy of each piece from published food composition data.",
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
