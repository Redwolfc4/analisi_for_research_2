const { chromium } = require('/run/media/salahudin/New Volume/github/analisi_for_research_2/frontend/node_modules/playwright');
const MAP = {
 'Semua Kelas (8)':'All classes (8)','8 Aktif':'8 active','Diagnostik':'Diagnostics','Hapus':'Remove',
 'RINGKASAN ESTIMASI PIRING (PLATE SUMMARY)':'Plate Estimate Summary','Jumlah Potong':'Pieces','Berat Referensi':'Reference mass',
 'Fisik: null (Belum Diukur)':'Weighed: none','Total Energi':'Total energy','Metode: B2':'Method: recipe energy',
 'Memiliki asumsi resep belum tervalidasi fisik (porsi proksi resep).':'Recipe assumptions are not validated physically (proxy portions).',
 'DISTRIBUSI KONTRIBUSI ENERGI PER KELAS':'Energy Contribution per Class','6 Kelas Aktif':'6 active classes',
};
const RE=[[/Kelas Aktif/,'active classes'],[/\bAktif\b/,'active'],[/Inferensi YOLOv8n/,'YOLOv8n inference'],[/Resolusi Asli:/,'Original resolution:'],[/Skala Render:/,'Render scale:'],[/Ukuran:/,'Size:']];
(async()=>{
 const b=await chromium.launch({executablePath:'/home/salahudin/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'}); const p=await b.newPage({viewport:{width:+process.argv[2],height:1100},deviceScaleFactor:3});
 await p.goto('http://localhost:3002/dashboard',{waitUntil:'networkidle'});
 await p.setInputFiles('input[type=file]','/run/media/salahudin/New Volume/github/analisi_for_research_2/backend/reports/e11b_app_evidence/golden_plate_0344.jpg');
 await p.waitForSelector('text=RINGKASAN ESTIMASI PIRING',{timeout:60000}); await p.waitForTimeout(2500);
 await p.evaluate(([MAP,RE])=>{
  const M={}; for(const k in MAP) M[k.toLowerCase()]=MAP[k];
  const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT); let n;
  while(n=w.nextNode()){ let t=n.nodeValue; const k=t.trim().toLowerCase();
    if(M[k]) { n.nodeValue=t.replace(t.trim(),M[k]); continue; }
    for(const [r,rep] of RE){ t=t.replace(new RegExp(r,'g'),rep); } n.nodeValue=t; }
  document.querySelectorAll('option').forEach(o=>{ const k=o.textContent.trim().toLowerCase(); if(M[k]) o.textContent=M[k]; });
 },[MAP,RE.map(([r,s])=>[r.source,s])]);
 await p.evaluate(()=>{
  const find=(t)=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(n.nodeValue.trim().toLowerCase()===t.toLowerCase())return n.parentElement}};
  const a=find('Plate Estimate Summary'), b=find('Ringkasan Dekonstruksi Bahan Piring (Formula B2)');
  let col=a; while(!col.contains(b)) col=col.parentElement;
  let ca=a; while(ca.parentElement!==col) ca=ca.parentElement;
  let cb=b; while(cb.parentElement!==col) cb=cb.parentElement;
  let hide=false; for(const ch of [...col.children]){ if(ch===cb) hide=true; if(hide) ch.style.display='none'; }
 });
 await p.waitForTimeout(500);
 const g=async(t)=>await p.locator('text='+t).first().boundingBox();
 let clip;
 if(process.argv[3]==='left'){ const v=await g('YOLO Visualizer'), o=await g('Original resolution'), d=await g('Diagnostics');
   clip={x:v.x-52,y:v.y-30,width:(d.x+d.width+36)-(v.x-52),height:(o.y+o.height+26)-(v.y-30)}; }
 else { const pe=await g('Plate Estimate Summary'), th=await g('Theoretical Model'), last=await p.locator('text=10.8%').first().boundingBox();
   clip={x:pe.x-52,y:pe.y-34,width:(th.x+th.width+36)-(pe.x-52),height:(last.y+last.height+70)-(pe.y-34)}; }
 console.log(JSON.stringify(clip));
 await p.screenshot({path:'fig6_'+process.argv[3]+'.png',fullPage:true,clip});
 await b.close();
})();
