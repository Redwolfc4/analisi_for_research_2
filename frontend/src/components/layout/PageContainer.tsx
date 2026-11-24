"use client";

import React from "react";
import { PageContainerProps } from "@/types";

export type { PageContainerProps };

export const PageContainer: React.FC<PageContainerProps> = ({
  children,
  className = "",
}) => {
  return (
    <div className={`w-full mx-auto px-4 sm:px-6 lg:px-8 xl:px-12 py-10 sm:py-14 space-y-12 sm:space-y-16 ${className}`}>
      {children}
    </div>
  );
};

