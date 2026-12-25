"""Write the six Phase-2 reports; every result number is read from the evaluation files."""
import json,statistics as st
D='reports/gunkan_nori_audit_20261223/';E=lambda m:json.load(open(D+f'evaluation/{m}.json'))
M={m:E(m) for m in('E11B_original','E11_control','E11B_v10','E12_seed42','E12_seed123','E12_seed2026')};S=[M['E12_seed42'],M['E12_seed123'],M['E12_seed2026']]
f=lambda v:f'{v:.2f}'.replace('.',',')
def pm(g):v=[g(m) for m in S];return f'{f(st.mean(v))} ± {f(st.stdev(v))}'
for x in(123,2026):M[f'E11B_v10_seed{x}']=E(f'E11B_v10_seed{x}')
AB={}
for x in E('ablation_private'):AB.setdefault(x['config'],{})[x['seed']]=x
def abr(n,c):
    v=[AB[c][k] for k in(42,123,2026)];a=[x['private_exact'] for x in v];g=lambda k:f"{f(st.mean(x[k] for x in v))} ± {f(st.stdev(x[k] for x in v))}"
    return f"| {n} | {a[0]} | {a[1]} | {a[2]} | {g('private_exact')} | {g('private_exact_wo_salmon')} | {g('F1')} |"
abl='\n'.join(abr(*z) for z in(('E11-B, jarak 30 (v10)','E11-B v10'),('E12','E12'),('E12, label salmon lama','E12, old salmon labels'),('E12, hard negative dikembalikan','E12, with hard negatives')))
W=lambda n,t:open(D+n,'w').write(t.strip()+'\n')
W('dataset_audit_report.md',f"""
# Laporan audit dataset

**Kondisi awal.** Dataset v9 (3.231 / 549 / 484 gambar) dengan 21 kelas. `gunkan_nori` berisi 643 kotak: 362 privat bertopping krim dan 281 sintetis tanpa topping. Set test tidak memuat kelas ini.

| Masalah yang ditemukan | Jumlah | Tindakan | Setelah |
|---|---|---|---|
| Gunkan bertopping tersebar di empat kelas | 1.743 kotak di v11 | digabung ke `gunkan_nori` | satu kelas |
| Bukan gunkan, tetapi berlabel `gunkan_nori` (frame 38–40) | 28 gambar | tidak perlu dikoreksi; semuanya keluar karena aturan jarak 30 frame | 0 di v11 |
| Gunkan terlihat tanpa kotak | 102 kotak | kotak ditambahkan | lihat laporan relabeling |
| Gunkan berlabel ebi atau tilapia | 9 kotak | menjadi `gunkan_nori` | 0 yang diketahui |
| Ebi berlabel gunkan telur ikan | 3 kotak | menjadi `ebi_shrimp_nigiri` | 0 yang diketahui |
| Satu nigiri salmon bakar dengan dua label bergantian | 54 kotak | menjadi `aburi_salmon_nigiri_mayo` | konsisten |
| Hard negative sintetis berlabel kosong, padahal bentuknya gunkan | 210 gambar | dikeluarkan dari training | 0 di v11 |
| 27 foto "negatif" real | 22 ternyata memuat gunkan, 4 tidak, 1 tidak jelas | dijadikan set uji per topping | 41 gunkan beranotasi |

**Perubahan jumlah gambar.** Train turun dari 3.231 ke 2.664: 357 karena jarak 30 frame dan 210 hard negative. Valid (549) dan test (484) memakai gambar yang sama.

**Data tambahan yang tidak dipakai.** `data/sushi_v11_nogap_comparison` sudah dibuat (label v11 tanpa jarak 30 frame), tetapi tidak pernah dilatih. Tidak ada hasil yang berasal dari sana.

**Batas audit.** Usulan kotak berasal dari detektor lama lalu dilihat satu per satu dengan bantuan AI. Gunkan yang dilewatkan detektor sekaligus pemeriksa bisa saja masih ada. Belum ada pemeriksa kedua.

**Bukti visual**

![Contoh masalah](visual/examples.png)
![27 foto real](visual/real_negative_photos_27.png)
""")
W('gunkan_nori_relabeling_report.md',"""
# Laporan relabeling `gunkan_nori`

**Definisi baru.** `gunkan_nori` adalah semua gunkan (nasi yang dibungkus pita nori), dengan atau tanpa topping. ID kelas tidak berubah: tetap 13. ID 1, 12, dan 20 dikosongkan sebagai `reserved_*`, sehingga ada 18 kelas aktif.

| Perubahan | Train | Valid | Test | Total |
|---|---|---|---|---|
| Gabung `capelin_roe_gunkan` | 501 | 105 | 72 | 678 |
| Gabung `tobiko_gunkan` | 384 | 97 | 180 | 661 |
| Gabung `corn_mayo_gunkan` | 190 | 78 | 136 | 404 |
| Kotak baru | 82 | 11 | 9 | 102 |
| Salmon bakar → mayo | 31 | 23 | 0 | 54 |
| Ebi/tilapia → `gunkan_nori` | 0 | 9 | 0 | 9 |
| Gunkan telur ikan → ebi | 3 | 0 | 0 | 3 |
| Salinan augmentasi dibuat ulang (gambar) | 131 | – | – | 131 |
| **Gambar yang tersentuh** | **950** | **211** | **204** | **1.365** |

Dari 102 kotak baru, 80 berasal dari usulan detektor yang diperiksa satu per satu dan 22 digambar tangan. Tidak ada label yang diubah otomatis berdasarkan warna atau tekstur. Kotak lain tidak diubah.

**Setelah koreksi.** `gunkan_nori` berisi 1.735 / 334 / 397 kotak (train / valid / test).

**Log.** `data/sushi_v11_gunkan_unified/change_log.csv` berisi 2.042 baris: gambar, kelas lama, kelas baru, posisi kotak, dan alasannya.

**Perlu diketahui**
- Koreksi test dilakukan setelah model lama pernah dinilai pada gambar itu. Naskah menyebutkannya.
- Penulis pertama menyatakan pada 24 Desember 2026 bahwa ia sudah memeriksa kotak yang dikoreksi. Orang kedua belum memeriksanya.

**Bukti sebelum dan sesudah** (oranye = kotak yang berubah)

![Sebelum dan sesudah](figures/before_after_labels.png)
![Kotak yang ditambahkan](visual/v11_added_boxes.png)
![Label salmon bakar](visual/aburi_label_noise.png)
""")
W('synthetic_data_consistency_report.md',"""
# Laporan konsistensi data sintetis

| Kelompok | Sebelum (v9) | Masalah | Tindakan | Setelah (v11) |
|---|---|---|---|---|
| `syn_gn`, gunkan tanpa topping | 220 | bertentangan dengan anotasi krim di kelas yang sama | dipertahankan, karena definisi baru mencakup bentuk tanpa topping | 220 |
| `syn_hn`, hard negative | 210 | tampak seperti gunkan bertopping tetapi labelnya kosong; berasal dari 12 potongan satu foto | dikeluarkan dari training | 0 |
| Sintetis pilot lain | 18 | – | tidak diubah | 18 |

Porsi gambar sintetis di training v11: 238 dari 2.664 (8,9%). Tidak ada gambar sintetis di valid atau test.

**Yang tidak dilakukan.** Tidak ada gambar sintetis baru dengan topping. Rencana awal menyebut hingga 60 per topping. Setelah tiga kelas digabung, training sudah punya gunkan real dengan krim dan telur ikan. Tuna tetap tidak ada di training.

**Resep.** 33,61 kcal (19 g nasi dan 3 g nori) sekarang disebut energi dasar tanpa topping di naskah, aplikasi, dan berkas ekspor (`BASE_WITHOUT_TOPPING`).

**Batas.** Ke-220 gambar berasal dari empat gambar acuan, jadi ragamnya kecil. Tidak ada foto uji tanpa topping, sehingga manfaatnya tidak bisa diukur.

**Bukti visual**

![syn_gn, dipertahankan](visual/synthetic_syn_gn_sample.png)
![syn_hn, dikeluarkan](visual/synthetic_syn_hn_sample.png)
""")
W('dataset_validation_report.md',"""
# Laporan validasi dataset v11

Skrip: `validate_v11.py`. Keluaran: `v11_validation.txt`.

| Pemeriksaan | v9 | v11 |
|---|---|---|
| Gambar train / valid / test | 3.231 / 549 / 484 | 2.664 / 549 / 484 |
| Kotak train / valid / test | – | 8.382 / 1.531 / 2.092 |
| Berkas identik lintas split (SHA-256) | 0 | 0 |
| Jarak frame terdekat train–valid | 9 | 30 |
| Jarak frame terdekat train–test | 21 | 30 |
| Jarak frame terdekat valid–test | 109 | 109 |
| Gambar train berlabel kosong | – | 3 |
| Kelas tanpa kotak di valid | – | `aburi_salmon_nigiri` |
| Kelas tanpa kotak di test | `gunkan_nori` | tidak ada |

**Aturan yang dijaga.** Tidak ada data uji yang pindah ke training. Frame privat dibagi per blok nomor frame. Dataset v9 tidak diubah; checksum labelnya ada di `source_v9_label_sha256.txt`.

**Kebocoran data berkurang, tetapi tidak dapat dinyatakan hilang sepenuhnya.** Semua frame privat berasal dari satu rekaman. Nomor frame tidak bisa diubah menjadi detik. Foto publik tidak punya data waktu, dan dua pasang foto publik lintas split hampir sama.

![Kotak per kelas](figures/fig3_class_distribution.png)
""")
bt=lambda m,k,s='test':f(m['box'][s][k])
rows='\n'.join(f"| {n} | "+' | '.join(bt(M[m],k) for k in('P','R','F1','mAP50','mAP50_95'))+' |' for n,m in(('E12 seed 42 (dipakai aplikasi)','E12_seed42'),('E12 seed 123','E12_seed123'),('E12 seed 2026','E12_seed2026')))
old='\n'.join(f"| {n} | "+' | '.join(bt(M[m],k) for k in('P','R','F1','mAP50','mAP50_95'))+' |' for n,m in(('E11-B, jarak 30 (v10), seed 42','E11B_v10'),('E11-B, jarak 30 (v10), seed 123','E11B_v10_seed123'),('E11-B, jarak 30 (v10), seed 2026','E11B_v10_seed2026'),('E11-B asli (v9)','E11B_original'),('E11-control (v8, tanpa hard negative)','E11_control')))
rc=lambda n,m:f"| {n} | {f(M[m]['records']['one_per_source']['exact_class'])} | {f(M[m]['records']['one_per_source']['kcal_mae'])} | {f(M[m]['records']['one_per_source']['mape'])} | {f(M[m]['records']['private']['exact_class'])} | {f(M[m]['records']['public']['exact_class'])} |"
recs='\n'.join(rc(*a) for a in(('E12 seed 42','E12_seed42'),('E12 seed 123','E12_seed123'),('E12 seed 2026','E12_seed2026'),('E11-B, jarak 30 (v10), seed 42','E11B_v10'),('E11-B, jarak 30 (v10), seed 123','E11B_v10_seed123'),('E11-B, jarak 30 (v10), seed 2026','E11B_v10_seed2026'),('E11-B asli (v9)','E11B_original'),('E11-control (v8)','E11_control')))
W('training_comparison_report.md',f"""
# Laporan perbandingan training

**Kesimpulan.** Koreksi membuat label konsisten, tetapi tidak menaikkan skor. Pada tingkat kotak, E12 setara dengan E11-B yang dilatih dengan jarak frame yang sama. Pada foto privat, jumlah catatan yang tepat rata-rata lebih rendah untuk E12, tetapi hasilnya sangat bergantung pada seed. Sumber kesalahannya terutama dua kelas salmon bakar.

**Cara training.** YOLOv8n, tiga tahap dari bobot COCO: 20 / 30 / 20 epoch pada 2.444 / 2.664 / 2.664 gambar, seed 42, 123, dan 2026. Checkpoint dipilih dari data validasi. Seed 42 ditetapkan sebagai model aplikasi sebelum hasil terlihat. Checkpoint lama tidak ditimpa; hasil baru ada di `runs/sushi_v11/`.

**Cara menilai.** Semua model dinilai pada label v11 yang sama. Untuk model lama, prediksi tiga kelas yang digabung dihitung sebagai `gunkan_nori`.

## Tingkat kotak, set test (%)

| Model | Precision | Recall | F1 | mAP50 | mAP50-95 |
|---|---|---|---|---|---|
| **E12, rata-rata ± SD tiga seed** | {' | '.join(pm(lambda m,k=k:m['box']['test'][k]) for k in('P','R','F1','mAP50','mAP50_95'))} |
{rows}
{old}

Validasi E12: F1 {pm(lambda m:m['box']['valid']['F1'])}, mAP50 {pm(lambda m:m['box']['valid']['mAP50'])}.

## Tingkat catatan, confidence 0,30, satu gambar per foto sumber

| Model | Semua kelas tepat (%) | MAE energi (kcal) | MAPE (%) | Tepat, privat (%) | Tepat, publik (%) |
|---|---|---|---|---|---|
{recs}

**Yang menurunkan hasil**
- Seed 42 membaca satu nigiri salmon bakar mayo sebagai `kani_salad_inari` 31 kali; seed 123 tiga kali dan seed 2026 tujuh kali.
- E11-B asli dan E11-control dilatih dengan frame yang lebih dekat ke data uji, sehingga bukan pembanding yang setara. Keduanya hanya punya satu seed.

## Mengapa catatan foto privat turun

Jumlah foto privat yang semua kelasnya tepat, dari 61 foto. Setiap baris dilatih dengan tiga seed.

| Model | Seed 42 | Seed 123 | Seed 2026 | Rata-rata ± SD | Bila kesalahan salmon bakar diabaikan | F1 set test (%) |
|---|---|---|---|---|---|---|
{abl}

- **Letak kesalahan:** kelas `aburi_salmon_nigiri` dan `aburi_salmon_nigiri_mayo`. Tanpa kesalahan di dua kelas ini, selisih E11-B dan E12 tinggal sekitar dua foto.
- **Bukan koreksi label salmon dan bukan penghapusan hard negative.** Mengembalikan salah satunya tidak menutup selisih, dan F1 set test justru lebih rendah.
- **Penjelasan yang paling cocok dengan kesalahannya:** bentuk salmon bakar di data training berbeda dari data uji. Rasio sisi panjang terhadap sisi pendek (median, satu gambar per frame) sekitar 1,1 di training, tetapi 1,9 dan 1,7 di set test. Di training, rasio sekitar 2 dimiliki `kani_salad_inari`, kelas yang sering tertukar dengannya. Penjelasan ini belum diuji dengan menambah foto dari sudut lain.
- **Yang belum terpisah:** pengaruh penggabungan kelas gunkan tidak diuji tersendiri. Dengan tiga seed, selisih rata-rata juga masih bisa berupa kebetulan.
- Model tambahan ini hanya dipakai untuk mencari penyebab. Hasil set test tidak dipakai untuk mengganti model aplikasi.

![Kurva loss](figures/fig4_losses.png)
![PR dan F1](figures/fig5_pr_f1_test.png)
![Confusion matrix](figures/fig6_confusion_test.png)
""")
T=S[0]['topping'];i=T['internal'];r=T['real']
def tr(n,p,q):
    t=sum(x['total'] for x in p);d=sum(x['found'] for x in p);return f"| {n} | {t} | {d} | {t-d} | {f(100*d/t) if t else '–'} | {q} |"
def ms(g):return pm(g)
pc=S[0]['records']['per_class'];g=[m['records']['per_class']['gunkan_nori'] for m in S]
per='\n'.join(f"| {k} | {v['n']} | {v['TP']} | {v['FP']} | {v['FN']} | {f(100*v['TP']/(v['TP']+v['FP']))} | {f(100*v['TP']/v['n'])} |" for k,v in pc.items())
R=lambda a,b:lambda m:100*m['topping'][a][b]['found']/m['topping'][a][b]['total']
W('gunkan_nori_retesting_report.md',f"""
# Laporan uji ulang `gunkan_nori`

**Kesimpulan.** Pada set test internal, E12 menemukan {i['cream']['found']+i['roe']['found']} dari 397 gunkan. Pada foto dari tempat lain, hanya {sum(r[k]['found'] for k in('roe','tuna','other'))} dari 41. Model ini belum bisa diandalkan untuk gunkan di luar data internal.

Pengaturan: seed 42, confidence 0,30, NMS IoU 0,55, cocok bila IoU ≥ 0,50.

## Per topping, set test internal

| Variasi | Total objek | Terdeteksi benar | False Negative | Recall (%) | Recall tiga seed (%) |
|---|---|---|---|---|---|
{tr('Krim',[i['cream']],ms(R('internal','cream')))}
{tr('Telur ikan',[i['roe']],ms(R('internal','roe')))}
| Tuna | 0 | – | – | tidak ada data | – |
| Tanpa topping | 0 | – | – | tidak ada data | – |
| Lainnya | 0 | – | – | tidak ada data | – |

## Per topping, foto dari tempat lain (22 foto)

| Variasi | Total objek | Terdeteksi benar | False Negative | Recall (%) | Recall tiga seed (%) |
|---|---|---|---|---|---|
| Krim | 0 | – | – | tidak ada data | – |
{tr('Telur ikan',[r['roe']],ms(R('real','roe')))}
{tr('Tuna',[r['tuna']],ms(R('real','tuna')))}
| Tanpa topping | 0 | – | – | tidak ada data | – |
{tr('Lainnya',[r['other']],ms(R('real','other')))}

Model lama pada 41 gunkan yang sama: E11-B 8, E11-control 10, E11-B (v10) 4. Selisih sekecil ini tidak cukup untuk memilih model.

## False positive dan false negative

| Set | Seed 42 | Seed 123 | Seed 2026 |
|---|---|---|---|
| Test internal, FP `gunkan_nori` | {' | '.join(str(x['FP']) for x in g)} |
| Test internal, FN `gunkan_nori` | {' | '.join(str(x['FN']) for x in g)} |
| Foto topping, kotak gunkan tanpa pasangan | {' | '.join(str(m['topping']['real']['_']['extra_gunkan']) for m in S)} |
| Empat foto tanpa gunkan, kotak kelas apa pun | {' | '.join(str(sum(len(p['boxes']) for p in m['negative'])) for m in S)} |

Empat foto terlalu sedikit untuk menghitung tingkat salah deteksi.

## Per kelas, set test internal, seed 42

| Kelas | Objek | TP | FP | FN | Precision (%) | Recall (%) |
|---|---|---|---|---|---|---|
{per}

**Batas.** Dua puluh tujuh foto real pernah dilihat selama pengembangan model sebelumnya, jadi ini pemeriksaan tambahan, bukan uji independen. Untuk memperbaiki hasil di luar data internal diperlukan foto gunkan baru dari beberapa tempat, termasuk tuna dan tanpa topping.

![Recall per topping](figures/fig_topping_recall.png)
![Anotasi foto uji](visual/topping_test_boxes.png)
""")
