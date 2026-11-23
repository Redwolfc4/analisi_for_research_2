/**
 * Centralized Canonical Classes & Visual Styling Constants
 * ========================================================
 * Single authoritative source of truth for the 11 Private11 sushi classes,
 * mapping canonical names to display labels, categories, Hexadecimal canvas colors,
 * and Tailwind CSS badge/border styles.
 */

import { SushiCategory, ClassColorStyle, ClassVisualConfig } from "@/types";

export type { SushiCategory, ClassColorStyle, ClassVisualConfig };

export const CANONICAL_CLASSES: Record<string, ClassVisualConfig> = {
  aburi_salmon_nigiri: {
    id: 0,
    canonicalName: "aburi_salmon_nigiri",
    displayName: "Aburi Salmon Nigiri",
    category: "Nigiri",
    hexColor: "#f59e0b", // Amber
    tailwind: {
      border: "border-orange-500",
      bg: "bg-orange-500/15",
      text: "text-orange-400",
      badgeBorder: "border-orange-500/70",
    },
  },
  aburi_salmon_nigiri_mayo: {
    id: 1,
    canonicalName: "aburi_salmon_nigiri_mayo",
    displayName: "Aburi Salmon Mayo",
    category: "Nigiri",
    hexColor: "#fbbf24", // Warm Yellow
    tailwind: {
      border: "border-amber-400",
      bg: "bg-amber-400/15",
      text: "text-amber-300",
      badgeBorder: "border-amber-400/70",
    },
  },
  corn_mayo_gunkan: {
    id: 2,
    canonicalName: "corn_mayo_gunkan",
    displayName: "Corn Mayo Gunkan",
    category: "Gunkan",
    hexColor: "#eab308", // Golden Yellow
    tailwind: {
      border: "border-yellow-400",
      bg: "bg-yellow-400/15",
      text: "text-yellow-300",
      badgeBorder: "border-yellow-400/70",
    },
  },
  gunkan_nori: {
    id: 3,
    canonicalName: "gunkan_nori",
    displayName: "Gunkan Nori (Subsumed)",
    category: "Component",
    hexColor: "#94a3b8", // Slate (Subsumed component wrapper)
    tailwind: {
      border: "border-slate-500",
      bg: "bg-slate-500/15",
      text: "text-slate-400",
      badgeBorder: "border-slate-500/70",
    },
  },
  kani_nigiri: {
    id: 4,
    canonicalName: "kani_nigiri",
    displayName: "Kani Nigiri",
    category: "Nigiri",
    hexColor: "#ef4444", // Red / Crab
    tailwind: {
      border: "border-amber-400",
      bg: "bg-amber-400/15",
      text: "text-amber-300",
      badgeBorder: "border-amber-400/70",
    },
  },
  kani_salad_inari: {
    id: 5,
    canonicalName: "kani_salad_inari",
    displayName: "Kani Salad Inari",
    category: "Inari",
    hexColor: "#d97706", // Brownish Amber
    tailwind: {
      border: "border-yellow-600",
      bg: "bg-yellow-600/15",
      text: "text-yellow-400",
      badgeBorder: "border-yellow-600/70",
    },
  },
  kappa_maki: {
    id: 6,
    canonicalName: "kappa_maki",
    displayName: "Kappa Maki",
    category: "Maki",
    hexColor: "#22c55e", // Emerald / Cucumber Green
    tailwind: {
      border: "border-emerald-400",
      bg: "bg-emerald-400/15",
      text: "text-emerald-300",
      badgeBorder: "border-emerald-400/70",
    },
  },
  tamago_kani_uramaki: {
    id: 7,
    canonicalName: "tamago_kani_uramaki",
    displayName: "Tamago Kani Uramaki",
    category: "Uramaki",
    hexColor: "#f97316", // Orange
    tailwind: {
      border: "border-orange-400",
      bg: "bg-orange-400/15",
      text: "text-orange-300",
      badgeBorder: "border-orange-400/70",
    },
  },
  tamago_maki: {
    id: 8,
    canonicalName: "tamago_maki",
    displayName: "Tamago Maki",
    category: "Maki",
    hexColor: "#a855f7", // Purple
    tailwind: {
      border: "border-purple-400",
      bg: "bg-purple-400/15",
      text: "text-purple-300",
      badgeBorder: "border-purple-400/70",
    },
  },
  tamago_nigiri: {
    id: 9,
    canonicalName: "tamago_nigiri",
    displayName: "Tamago Nigiri",
    category: "Nigiri",
    hexColor: "#eab308", // Egg Yellow
    tailwind: {
      border: "border-yellow-400",
      bg: "bg-yellow-400/15",
      text: "text-yellow-300",
      badgeBorder: "border-yellow-400/70",
    },
  },
  tobiko_gunkan: {
    id: 10,
    canonicalName: "tobiko_gunkan",
    displayName: "Tobiko Gunkan",
    category: "Gunkan",
    hexColor: "#f43f5e", // Rose / Roe Red
    tailwind: {
      border: "border-rose-500",
      bg: "bg-rose-500/15",
      text: "text-rose-300",
      badgeBorder: "border-rose-500/70",
    },
  },
  // Unified 20 Classes additions
  hokkigai_surf_clam_nigiri: {
    id: 0,
    canonicalName: "hokkigai_surf_clam_nigiri",
    displayName: "Hokkigai Surf Clam",
    category: "Nigiri",
    hexColor: "#fb7185", // Rose Coral
    tailwind: {
      border: "border-rose-400",
      bg: "bg-rose-400/20",
      text: "text-rose-300",
      badgeBorder: "border-rose-400/70",
    },
  },
  capelin_roe_gunkan: {
    id: 1,
    canonicalName: "capelin_roe_gunkan",
    displayName: "Capelin Roe Gunkan",
    category: "Gunkan",
    hexColor: "#fb923c", // Orange
    tailwind: {
      border: "border-orange-400",
      bg: "bg-orange-400/20",
      text: "text-orange-300",
      badgeBorder: "border-orange-400/70",
    },
  },
  crab_meat_nigiri: {
    id: 2,
    canonicalName: "crab_meat_nigiri",
    displayName: "Crab Meat Nigiri",
    category: "Nigiri",
    hexColor: "#f87171", // Coral Red
    tailwind: {
      border: "border-red-400",
      bg: "bg-red-400/20",
      text: "text-red-300",
      badgeBorder: "border-red-400/70",
    },
  },
  plain_inari: {
    id: 3,
    canonicalName: "plain_inari",
    displayName: "Plain Inari",
    category: "Inari",
    hexColor: "#d97706", // Amber Brown
    tailwind: {
      border: "border-amber-600",
      bg: "bg-amber-600/20",
      text: "text-amber-400",
      badgeBorder: "border-amber-600/70",
    },
  },
  tako_octopus_nigiri: {
    id: 4,
    canonicalName: "tako_octopus_nigiri",
    displayName: "Tako Octopus Nigiri",
    category: "Nigiri",
    hexColor: "#c084fc", // Purple/Violet
    tailwind: {
      border: "border-purple-400",
      bg: "bg-purple-400/20",
      text: "text-purple-300",
      badgeBorder: "border-purple-400/70",
    },
  },
  ebi_shrimp_nigiri: {
    id: 6,
    canonicalName: "ebi_shrimp_nigiri",
    displayName: "Ebi Shrimp Nigiri",
    category: "Nigiri",
    hexColor: "#38bdf8", // Sky Blue
    tailwind: {
      border: "border-sky-400",
      bg: "bg-sky-400/20",
      text: "text-sky-300",
      badgeBorder: "border-sky-400/70",
    },
  },
  tamago_nigiri_classic: {
    id: 7,
    canonicalName: "tamago_nigiri_classic",
    displayName: "Tamago Nigiri Classic",
    category: "Nigiri",
    hexColor: "#facc15", // Bright Yellow
    tailwind: {
      border: "border-yellow-400",
      bg: "bg-yellow-400/20",
      text: "text-yellow-300",
      badgeBorder: "border-yellow-400/70",
    },
  },
  tilapia_nigiri: {
    id: 8,
    canonicalName: "tilapia_nigiri",
    displayName: "Tilapia Nigiri",
    category: "Nigiri",
    hexColor: "#93c5fd", // Light Blue
    tailwind: {
      border: "border-blue-300",
      bg: "bg-blue-300/20",
      text: "text-blue-200",
      badgeBorder: "border-blue-300/70",
    },
  },
  maguro_tuna_nigiri: {
    id: 9,
    canonicalName: "maguro_tuna_nigiri",
    displayName: "Maguro Tuna Nigiri",
    category: "Nigiri",
    hexColor: "#dc2626", // Deep Crimson Red
    tailwind: {
      border: "border-red-600",
      bg: "bg-red-600/20",
      text: "text-red-400",
      badgeBorder: "border-red-600/70",
    },
  },
  // Legacy & Compatibility Aliases
  salmon_nigiri: {
    id: 11,
    canonicalName: "salmon_nigiri",
    displayName: "Salmon Nigiri",
    category: "Nigiri",
    hexColor: "#f97316",
    tailwind: {
      border: "border-orange-500",
      bg: "bg-orange-500/20",
      text: "text-orange-400",
      badgeBorder: "border-orange-500/70",
    },
  },
  tuna_maki: {
    id: 12,
    canonicalName: "tuna_maki",
    displayName: "Tuna Maki",
    category: "Maki",
    hexColor: "#ef4444",
    tailwind: {
      border: "border-red-500",
      bg: "bg-red-500/20",
      text: "text-red-400",
      badgeBorder: "border-red-500/70",
    },
  },
  inari_sushi: {
    id: 13,
    canonicalName: "inari_sushi",
    displayName: "Inari Sushi",
    category: "Inari",
    hexColor: "#d97706",
    tailwind: {
      border: "border-yellow-600",
      bg: "bg-yellow-600/20",
      text: "text-yellow-500",
      badgeBorder: "border-yellow-600/70",
    },
  },
  saba_nigiri: {
    id: 14,
    canonicalName: "saba_nigiri",
    displayName: "Saba Nigiri",
    category: "Nigiri",
    hexColor: "#60a5fa",
    tailwind: {
      border: "border-blue-400",
      bg: "bg-blue-400/20",
      text: "text-blue-300",
      badgeBorder: "border-blue-400/70",
    },
  },
  ebi_nigiri: {
    id: 15,
    canonicalName: "ebi_nigiri",
    displayName: "Ebi Nigiri",
    category: "Nigiri",
    hexColor: "#22d3ee",
    tailwind: {
      border: "border-cyan-400",
      bg: "bg-cyan-400/20",
      text: "text-cyan-300",
      badgeBorder: "border-cyan-400/70",
    },
  },
  unagi_nigiri: {
    id: 16,
    canonicalName: "unagi_nigiri",
    displayName: "Unagi Nigiri",
    category: "Nigiri",
    hexColor: "#b45309",
    tailwind: {
      border: "border-amber-700",
      bg: "bg-amber-700/20",
      text: "text-amber-600",
      badgeBorder: "border-amber-700/70",
    },
  },
};

export const DEFAULT_CLASS_CONFIG: ClassVisualConfig = {
  id: -1,
  canonicalName: "unknown",
  displayName: "Unknown Sushi",
  category: "Nigiri",
  hexColor: "#38bdf8", // Sky Blue default
  tailwind: {
    border: "border-sky-400",
    bg: "bg-sky-400/15",
    text: "text-sky-300",
    badgeBorder: "border-sky-400/70",
  },
};

/**
 * Retrieves the complete visual configuration for a canonical class name.
 */
export function getClassVisualConfig(className: string): ClassVisualConfig {
  return CANONICAL_CLASSES[className] || DEFAULT_CLASS_CONFIG;
}

/**
 * Retrieves the Hexadecimal color code for canvas annotation.
 */
export function getClassHexColor(className: string): string {
  return getClassVisualConfig(className).hexColor;
}

/**
 * Retrieves Tailwind CSS styles { border, bg, text } for UI overlays.
 */
export function getClassColor(className: string): {
  border: string;
  bg: string;
  text: string;
} {
  const cfg = getClassVisualConfig(className);
  return {
    border: cfg.tailwind.border,
    bg: cfg.tailwind.bg,
    text: cfg.tailwind.text,
  };
}
