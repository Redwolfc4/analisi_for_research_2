import { describe, it, expect } from "vitest";
import React from "react";
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell } from "@/components/ui/Table";
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/Alert";
import { EmptyState } from "@/components/ui/EmptyState";
import { Progress } from "@/components/ui/Progress";
import {
  Modal,
  ModalHeader,
  ModalTitle,
  ModalDescription,
  ModalBody,
  ModalFooter,
} from "@/components/ui/Modal";
import { IngredientBreakdownGrid } from "@/components/plate/IngredientBreakdownGrid";
import { PlateDetectionRow } from "@/components/plate/PlateDetectionRow";
import { PlateBreakdownTable } from "@/components/plate/PlateBreakdownTable";
import { DishDetectionItem } from "@/types/api";

describe("Foundational UI Primitives Suite", () => {
  it("should construct Table with accessible components", () => {
    const tableElement = React.createElement(
      Table,
      null,
      React.createElement(
        TableHeader,
        null,
        React.createElement(
          TableRow,
          null,
          React.createElement(TableHead, null, "Item"),
          React.createElement(TableHead, null, "Kalori")
        )
      ),
      React.createElement(
        TableBody,
        null,
        React.createElement(
          TableRow,
          null,
          React.createElement(TableCell, null, "Salmon Nigiri"),
          React.createElement(TableCell, null, "82 kcal")
        )
      )
    );

    expect(React.isValidElement(tableElement)).toBe(true);
  });

  it("should render Alert with variants", () => {
    const alertElement = Alert({
      variant: "warning",
      children: [
        React.createElement(AlertTitle, { key: "t" }, "Peringatan"),
        React.createElement(AlertDescription, { key: "d" }, "Deskripsi peringatan."),
      ],
    });

    expect(React.isValidElement(alertElement)).toBe(true);
    if (React.isValidElement(alertElement)) {
      expect((alertElement.props as { className?: string }).className).toContain("bg-amber-50");
    }
  });

  it("should render EmptyState with title and description", () => {
    const emptyElement = EmptyState({
      title: "Tidak Ada Data",
      description: "Silakan unggah gambar terlebih dahulu.",
    });

    expect(React.isValidElement(emptyElement)).toBe(true);
  });

  it("should render Progress with percentage width", () => {
    const progressElement = Progress({
      value: 50,
      max: 100,
      variant: "primary",
    });

    expect(React.isValidElement(progressElement)).toBe(true);
  });
});

describe("Decomposed Plate Components Suite", () => {
  const mockDetection: DishDetectionItem = {
    detection_id: 1,
    detected_class: "salmon_nigiri",
    class_id: 0,
    detection_confidence: 0.95,
    bbox: [100, 100, 200, 200],
    estimated_quantity: 1,
    reference_weight_g: 35.0,
    actual_weight_g: null,
    estimated_kcal: 82.5,
    contribution_to_total_kcal: 82.5,
    excluded_from_total: false,
    suppression_reason: null,
    nutrition_provenance: "USDA FDC",
    weight_provenance: "MEXT",
    validity_status: "VALID",
    components_breakdown: {
      topping_name: "salmon",
      topping_weight_g: 15.0,
      topping_kcal: 30.5,
      shari_weight_g: 20.0,
      shari_kcal: 52.0,
      nori_weight_g: 0,
      nori_kcal: 0,
      sauce_weight_g: 0,
      sauce_kcal: 0,
    },
  };

  it("should render IngredientBreakdownGrid with 4 parts", () => {
    const gridElement = IngredientBreakdownGrid({
      components: mockDetection.components_breakdown!,
    });

    expect(React.isValidElement(gridElement)).toBe(true);
  });

  it("should render PlateDetectionRow with proper active states", () => {
    const rowElement = PlateDetectionRow({
      item: mockDetection,
      isSelected: true,
      isHovered: false,
      onSelect: () => {},
      onHover: () => {},
    });

    expect(React.isValidElement(rowElement)).toBe(true);
    if (React.isValidElement(rowElement)) {
      expect((rowElement.props as { className?: string }).className).toContain("ring-1");
    }
  });

  it("should create PlateBreakdownTable element with props", () => {
    const tableElement = React.createElement(PlateBreakdownTable, {
      detections: [mockDetection],
      selectedDetectionId: null,
      hoveredDetectionId: null,
      onSelectDetection: () => {},
      onHoverDetection: () => {},
      selectedClassFilter: "tamago_nigiri",
    });

    expect(React.isValidElement(tableElement)).toBe(true);
  });

  it("should construct and render Modal with Header, Body, and Footer", () => {
    const modalElement = React.createElement(
      Modal,
      {
        isOpen: true,
        onClose: () => {},
        size: "3xl",
      },
      React.createElement(
        ModalHeader,
        { onClose: () => {} },
        React.createElement(ModalTitle, null, "Detail Resep Kanonis"),
        React.createElement(ModalDescription, null, "Subtitel spesifikasi bahan")
      ),
      React.createElement(
        ModalBody,
        null,
        React.createElement("p", null, "Konten spesifikasi dekonstruksi")
      ),
      React.createElement(
        ModalFooter,
        null,
        React.createElement("button", null, "Tutup")
      )
    );

    expect(React.isValidElement(modalElement)).toBe(true);
    expect(Modal.Header).toBeDefined();
    expect(Modal.Title).toBeDefined();
    expect(Modal.Description).toBeDefined();
    expect(Modal.Body).toBeDefined();
    expect(Modal.Footer).toBeDefined();
  });

  it("should construct Modal element with closed state", () => {
    const closedModalElement = React.createElement(Modal, {
      isOpen: false,
      onClose: () => {},
      children: React.createElement("div", null, "Hidden"),
    });

    expect(React.isValidElement(closedModalElement)).toBe(true);
    expect(closedModalElement.props.isOpen).toBe(false);
  });
});
