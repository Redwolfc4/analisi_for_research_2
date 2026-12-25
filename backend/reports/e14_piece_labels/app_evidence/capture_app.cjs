// Screenshots of the running application (English interface) with photograph 0344. Usage: node capture_app.cjs BASE_URL OUT_DIR [PHOTO]
const path = require('path');
const ROOT = path.resolve(__dirname, '../../../..');
const { chromium } = require(path.join(ROOT, 'frontend/node_modules/playwright'));
const [url, out] = [process.argv[2] || 'http://localhost:3002', process.argv[3] || __dirname];
(async () => {
  const b = await chromium.launch({ executablePath: process.env.PLAYWRIGHT_CHROMIUM_PATH || undefined });
  const p = await b.newPage({ viewport: { width: 1360, height: 1000 }, deviceScaleFactor: 3, acceptDownloads: true });
  await p.goto(url + '/dashboard', { waitUntil: 'networkidle' });
  if (!(await p.locator("input[type='file']").count())) await p.getByRole('button', { name: /^Analysis/ }).first().click();
  await p.waitForTimeout(800);
  const cards = await p.evaluate(() => {
    const col = document.querySelector('section.lg\\:col-span-7');
    const kids = [...col.children].map((e) => { const r = e.getBoundingClientRect(); return [r.x, r.y + scrollY, r.right, r.bottom + scrollY]; });
    return [Math.min(...kids.map((k) => k[0])), kids[0][1], Math.max(...kids.map((k) => k[2])), kids[kids.length - 1][3]];
  });
  const clip = ([x0, y0, x1, y1]) => ({ x: x0 - 6, y: y0 - 6, width: x1 - x0 + 12, height: y1 - y0 + 12 });
  await p.screenshot({ path: path.join(out, 'app_a_upload.png'), fullPage: true, clip: clip(cards) });
  await p.setInputFiles('input[type=file]', process.argv[4] || path.join(__dirname, 'golden_plate_0344.jpg'));
  await p.getByText('Plate summary').waitFor({ timeout: 60000 });
  await p.mouse.move(5, 5); await p.waitForTimeout(1500);
  const rects = await p.evaluate(() => {
    const r = (e) => { const q = e.getBoundingClientRect(); return [q.x, q.y + scrollY, q.right, q.bottom + scrollY]; };
    const R = [...document.querySelector('section.lg\\:col-span-5').children].map(r);
    return { canvas: r(document.querySelector('section.lg\\:col-span-7').children[0]), summary: [R[0][0], R[0][1], R[0][2], R[1][3]] };
  });
  await p.screenshot({ path: path.join(out, 'app_b_detections.png'), fullPage: true, clip: clip(rects.canvas) });
  await p.screenshot({ path: path.join(out, 'app_c_summary.png'), fullPage: true, clip: clip(rects.summary) });
  await p.screenshot({ path: path.join(out, 'app_full_page.png'), fullPage: true });
  await p.getByRole('button', { name: 'Export results' }).click();
  for (const name of ['Download JSON', 'Download CSV', 'Download annotated PNG', 'Download manifest']) {
    const w = p.waitForEvent('download');
    await p.getByRole('button', { name, exact: true }).click();
    const d = await w; await d.saveAs(path.join(out, d.suggestedFilename()));
  }
  await p.screenshot({ path: path.join(out, 'app_export_dialog.png') });
  await b.close();
})();
