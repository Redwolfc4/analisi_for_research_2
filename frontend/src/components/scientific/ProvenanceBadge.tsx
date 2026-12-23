import React from "react";
import { Badge } from "@/components/ui/Badge";
import type { ProvenanceBadgeProps } from "@/types";

export type { ProvenanceBadgeProps };

export const ProvenanceBadge: React.FC<ProvenanceBadgeProps> = ({ status }) => {
  switch (status) {
    case "EMPIRICALLY_VALIDATED":
      return <Badge variant="success">Weighed in a laboratory</Badge>;
    case "RECIPE_DERIVED_PROXY":
      return <Badge variant="warning">Recipe estimate</Badge>;
    case "UNVALIDATED_THEORETICAL":
    default:
      return <Badge variant="danger">Recipe estimate</Badge>;
  }
};

