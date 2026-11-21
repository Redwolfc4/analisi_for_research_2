import React from "react";
import { Badge } from "@/components/ui/Badge";
import type { ProvenanceBadgeProps } from "@/types";

export type { ProvenanceBadgeProps };

export const ProvenanceBadge: React.FC<ProvenanceBadgeProps> = ({ status }) => {
  switch (status) {
    case "EMPIRICALLY_VALIDATED":
      return <Badge variant="success">Empirical Lab Calibrated</Badge>;
    case "RECIPE_DERIVED_PROXY":
      return <Badge variant="warning">Verified Recipe Baseline</Badge>;
    case "UNVALIDATED_THEORETICAL":
    default:
      return <Badge variant="danger">Theoretical Model</Badge>;
  }
};

