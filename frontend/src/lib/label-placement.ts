/** Puts each box label above or below its box so that labels stay inside the image and do not cover each other. */

export interface LabelSpot {
  below: boolean;
  alignRight: boolean;
}

interface LabelInput {
  id: number;
  bbox: number[];
  text: string;
}

const CHAR_PX = 6.2;
const LABEL_H = 22;

export function placeLabels(items: LabelInput[], scale: number, imageWidth: number, imageHeight: number): Map<number, LabelSpot> {
  const W = imageWidth * scale;
  const H = imageHeight * scale;
  const placed: number[][] = [];
  const result = new Map<number, LabelSpot>();
  const overlap = (a: number[], b: number[]) =>
    Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  const boxes = items.map((i) => i.bbox.map((v) => v * scale));

  items.forEach((item, index) => {
    const [x1, y1, x2, y2] = boxes[index];
    const w = item.text.length * CHAR_PX + 18;
    let best: { spot: LabelSpot; rect: number[]; cost: number } | null = null;
    for (const below of [false, true]) {
      for (const alignRight of [false, true]) {
        const left = alignRight ? x2 - w : x1;
        const top = below ? y2 + 2 : y1 - LABEL_H - 2;
        const rect = [left, top, left + w, top + LABEL_H];
        const outside = w * LABEL_H - overlap(rect, [0, 0, W, H]);
        const onLabels = placed.reduce((s, p) => s + overlap(rect, p), 0);
        const onBoxes = boxes.reduce((s, b, k) => (k === index ? s : s + overlap(rect, b)), 0);
        const cost = 4 * outside + 4 * onLabels + onBoxes;
        if (!best || cost < best.cost - 1) best = { spot: { below, alignRight }, rect, cost };
      }
    }
    if (best) {
      placed.push(best.rect);
      result.set(item.id, best.spot);
    }
  });
  return result;
}
