/**
 * Content & Editorial Navigation Types
 * ====================================
 * Data contracts for marketing, documentation, navigation, and FAQ accordions.
 */

export interface NavItem {
  label: string;
  href: string;
  description?: string;
}

export interface FooterLink {
  label: string;
  href: string;
}

export interface FooterSection {
  title: string;
  links: FooterLink[];
}

export type FAQCategory = "Umum" | "Kalkulasi Gizi" | "AI & Model" | "Teknis";

export interface FAQItem {
  question: string;
  answer: string;
  category: FAQCategory;
}

export type PreviewMode = "detected" | "val_batch" | "raw";

export type AllowedImageExtension = "jpg" | "jpeg" | "png" | "webp";
