import { describe, expect, it } from "vitest";
import { placeLabels } from "@/lib/label-placement";

describe("placeLabels", () => {
  it("puts the label under a box that touches the top edge", () => {
    const spots = placeLabels([{ id: 1, bbox: [100, 0, 180, 80], text: "gunkan_nori 38%" }], 1, 640, 640);
    expect(spots.get(1)?.below).toBe(true);
  });

  it("aligns the label to the right near the right edge", () => {
    const spots = placeLabels([{ id: 1, bbox: [600, 200, 638, 260], text: "aburi_salmon_nigiri 60%" }], 1, 640, 640);
    expect(spots.get(1)).toEqual({ below: false, alignRight: true });
  });

  it("does not stack the labels of two neighbouring boxes", () => {
    const spots = placeLabels(
      [
        { id: 1, bbox: [300, 200, 350, 260], text: "kappa_maki 90%" },
        { id: 2, bbox: [310, 205, 360, 265], text: "kappa_maki 89%" },
      ],
      1, 640, 640
    );
    expect(spots.get(1)).not.toEqual(spots.get(2));
  });
});
