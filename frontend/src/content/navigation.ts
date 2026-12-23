import { NavItem, FooterSection } from "@/types";

export type { NavItem, FooterSection };

export const MAIN_NAV_ITEMS: NavItem[] = [
  { label: "Home", href: "/" },
  { label: "Dataset and model", href: "/dataset-model" },
  { label: "Evaluation", href: "/evaluation" },
  { label: "Documentation", href: "/docs" },
];

export const FOOTER_SECTIONS = [
  {
    title: "App",
    links: [
      { label: "Home", href: "/" },
      { label: "Example detections", href: "/#preview-deteksi" },
      { label: "How it works", href: "/#how-it-works" },
      { label: "Studio", href: "/dashboard" },
    ],
  },
  {
    title: "Dataset and model",
    links: [
      { label: "Sushi classes", href: "/dataset-model#dataset-content" },
      { label: "YOLOv8n detector", href: "/dataset-model#arsitektur" },
      { label: "Test results", href: "/evaluation" },
    ],
  },
  {
    title: "Help",
    links: [
      { label: "Energy data sources", href: "/#references" },
      { label: "Documentation and FAQ", href: "/docs" },
    ],
  },
];
