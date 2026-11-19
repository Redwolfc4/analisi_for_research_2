import React from "react";
import { Badge } from "@/components/ui/Badge";
import { EmpiricalValidationStatus } from "@/types/api";

interface ProvenanceBadgeProps {
  status: EmpiricalValidationStatus;
}

export const ProvenanceBadge: React.FC<ProvenanceBadgeProps> = ({ status }) => {
  switch (status) {
    case "EMPIRICALLY_VALIDATED":
      return <Badge variant="success">EMPIRICALLY_VALIDATED</Badge>;
    case "RECIPE_DERIVED_PROXY":
      return <Badge variant="warning">RECIPE_DERIVED_PROXY</Badge>;
    case "UNVALIDATED_THEORETICAL":
    default:
      return <Badge variant="danger">UNVALIDATED_THEORETICAL</Badge>;
  }
};

