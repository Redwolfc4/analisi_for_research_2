import { FAQItem, FAQCategory } from "@/types";

export type { FAQItem, FAQCategory };

export const FAQ_LIST: FAQItem[] = [
  {
    category: "General",
    question: "What does Sushi AI do?",
    answer:
      "It detects the sushi pieces in a photo, links each piece to a reference recipe and adds up the recipe energy. Each value in the result can be traced to a detection and a recipe.",
  },
  {
    category: "Model",
    question: "Which model does the app use?",
    answer:
      "The app uses YOLOv8n, checkpoint E12. The model was trained from COCO weights in three steps and detects 18 sushi classes. It predicts all pieces in one pass.",
  },
  {
    category: "Energy",
    question: "Is the food weighed?",
    answer:
      "No. The weights are reference portions assumed in this study, and the energy is a recipe calculation. The app cannot tell whether a real piece is larger or smaller than its reference portion.",
  },
  {
    category: "Energy",
    question: "What is the difference between B1 and B2?",
    answer:
      "B2 sums the energy of the rice, topping, nori and sauce. B1 multiplies the reference weight by the energy density of the class. The density comes from the same recipe, so B1 and B2 agree within rounding and do not validate each other.",
  },
  {
    category: "Energy",
    question: "Why is the energy of a gunkan so low?",
    answer:
      "The class gunkan_nori covers every gunkan, whatever its topping. The app does not identify the topping, so the 33.61 kcal is the base energy of 19 g rice and 3 g nori. The topping is not included, and the energy of the whole piece is higher.",
  },
  {
    category: "Energy",
    question: "Where do the energy values come from?",
    answer:
      "The energy per 100 g comes from the food composition databases described by Fukagawa et al. (2022) and by Watanabe and Kawai (2018). The CSV export lists the reference code of each component.",
  },
  {
    category: "Model",
    question: "Why does the confidence score differ between pieces?",
    answer:
      "The score shows how strongly the image features match a class. The camera angle, the lighting, overlapping pieces and sauce can change it.",
  },
  {
    category: "Technical",
    question: "What happens when the backend is offline?",
    answer:
      "The header shows OFFLINE. You can still open the pages, but a new analysis returns an error until the backend runs again.",
  },
  {
    category: "Technical",
    question: "What does the export contain?",
    answer:
      "The export has four files: the JSON result, a CSV with one row per detection, the annotated image and a manifest. The manifest lists the SHA-256 checksums of the photo and the other files.",
  },
  {
    category: "General",
    question: "Which image formats can I upload?",
    answer: "JPEG, PNG and WebP files up to 10 MB.",
  },
];
