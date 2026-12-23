import re,html,json,zipfile,sys
SRC='base_v2.docx';OUT=sys.argv[1]
z=zipfile.ZipFile(SRC);x=z.read('word/document.xml').decode()
esc=lambda s:html.escape(s,quote=False)
TX=re.compile(r'(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)')
ptext=lambda s:html.unescape(''.join(m[2] for m in TX.finditer(s)))
def paras():return list(re.finditer(r'<w:p[ >].*?</w:p>',x,flags=re.S))
def find(key):
    h=[m for m in paras() if key in ptext(m[0])];assert len(h)==1,(len(h),key[:60]);return h[0]
def subin(p,old,new):
    ms=list(TX.finditer(p));full=''.join(html.unescape(m[2]) for m in ms);assert full.count(old)==1,(full.count(old),old[:70])
    a=full.index(old);b=a+len(old);pos=0;out=[];last=0;done=False
    for m in ms:
        t=html.unescape(m[2]);s,e=pos,pos+len(t);pos=e
        if e<=a or s>=b:continue
        n=t[:max(0,a-s)]+('' if done else new)+t[max(0,b-s):];done=True
        out+=[p[last:m.start()],'<w:t xml:space="preserve">',esc(n),'</w:t>'];last=m.end()
    return ''.join(out)+p[last:]
def sub(key,old,new):
    global x;m=find(key);x=x[:m.start()]+subin(m[0],old,new)+x[m.end():]
def whole(key,new,keep=''):
    m=find(key);t=ptext(m[0]);assert t.startswith(keep) and 'instrText' not in m[0];sub(key,t[len(keep):],new)
def tail(key,new):
    t=ptext(find(key)[0]);e=t.rstrip()[-60:];sub(key,e,e+new)
def delete(key):
    global x;m=find(key);assert 'sectPr' not in m[0] and 'fldChar' not in m[0];x=x[:m.start()]+x[m.end():]
def tables():return list(re.finditer(r'<w:tbl>.*?</w:tbl>',x,flags=re.S))
def rows(t):return re.findall(r'<w:tr[ >].*?</w:tr>',t,flags=re.S)
def cells(r):return re.findall(r'<w:tc>.*?</w:tc>',r,flags=re.S)
def setcell(c,v):
    t=ptext(c);return subin(c,t,v)
def mkrow(r,vals):
    cs=cells(r);assert len(cs)==len(vals)
    for c,v in zip(cs,vals):r=r.replace(c,setcell(c,v),1) if ptext(c)!=v else r
    return r
def fill(r,vals):
    parts=re.split(r'(<w:tc>.*?</w:tc>)',r,flags=re.S);i=0
    for k,p in enumerate(parts):
        if p.startswith('<w:tc>'):parts[k]=setcell(p,vals[i]);i+=1
    assert i==len(vals);return ''.join(parts)
def puttable(i,new):
    global x;t=tables()[i];x=x[:t.start()]+new+x[t.end():]

# --- front matter
for d in('October 1, 2025','November 1, 2025','November 17, 2025','December 30, 2025'):sub(d,ptext(find(d)[0]).strip(),'To be set by the editor')
sub('10.63158/journalisi','v8i2','v9i1')
whole('Recording a mixed sushi plate requires','Recording a mixed sushi plate requires identifying each variety, counting the pieces, and calculating their energy values, and a missed, extra, or substituted item changes the recorded total. This study evaluates Sushi AI, an application that converts one photograph into a food record for review. It detects sushi with YOLOv8n, counts the boxes by class, and assigns recipe-based energy to each one. The E11-B detector was trained on 21 classes from public, private, and synthetic images, including synthetic hard negatives. On 484 internal test images from 214 source photographs, it reached 95.15% precision, 93.96% recall, 94.55% F1-score, and 96.83% mAP50. These main results use the original frame-block split; repeating the training with a wider gap between training and evaluation frames gave a lower F1-score (92.24%) and mAP50 (96.58%). For one image per source photograph, 67.3% of the exported records matched the annotated counts in every class. The mean absolute energy error was 19.49 kcal per image, an energy agreement of 84.57% (100% minus MAPE) with records built from the annotations and the same recipe table. Three of six new negative photographs received false gunkan_nori boxes worth 134.44 kcal at the diagnostic confidence threshold of 0.25, and the same value at the application threshold of 0.30. The backend passed 71 unit tests and 43 black-box cases, and the median request took 57 ms. Accuracy against weighed portions, performance on independent photographs, and the effect on user workload remain untested.','Abstract. ')
# --- terminology
K='This study addresses that gap with Sushi AI'
sub(K,'to state the detection and calorie accuracy of the exported record as percentages','to state the detection accuracy of the exported record and its energy agreement with the annotations as percentages')
# --- 2.4.3
K='Content checks covered the 4,291 images'
sub(K,'We inspected them visually and found different photographs of the same conveyor-belt setting with different plates, not duplicates. The public images carry no capture metadata, so we cannot rule out that some come from the same visit.','Visual inspection showed that two of these pairs are near duplicates, with the same table corner and almost the same arrangement of plates: one pair links validation and test, the other training and test. The other two pairs show different plates. Because pHash misses changes of viewpoint, we also matched local image features (ORB with a RANSAC homography) between one image of each public test photograph and the public training and validation photographs. For 75 of the 153 test photographs at least 40 features agreed. In the examples we inspected this meant the same conveyor belt and seating, though not always the same pieces. The public images carry no capture metadata, so they could not be split by visit, and the public results describe new photographs of familiar scenes.')
K='We retrained two detectors to see how much the gap matters'
sub(K,'which was trained in two stages, so they show the effect of the split and not the performance of the deployed detector. A further model started from the E10 checkpoint on v10 is not reported, because E10 was trained on the earlier split.','which was trained in three steps (Section 2.5), so they show the effect of the split and not the performance of the deployed detector. For that reason we also repeated all three training steps of E11-B on v10 with the original settings and seed 42, so that no step saw the removed frames. This model, E11-B (v10), was scored with the settings of Table 6 and is comparable with that table.')
# --- 2.5
K='All models use the YOLOv8n architecture.'
sub(K,'was trained in two steps. An earlier YOLOv8n checkpoint, started from COCO-pretrained weights, was trained for up to 30 epochs on Unified21 v8, which has no hard negatives. E11-B continued from that checkpoint for 20 epochs on Unified21 v9, which adds the 210 hard negatives. Because only E11-B is reported, the effect of the synthetic negatives is not isolated.','was trained in three steps. The first started from COCO-pretrained weights and ran for 20 epochs on the training data without the 220 synthetic gunkan_nori images. The second continued for 30 epochs on Unified21 v8, which adds those images but has no hard negatives. E11-B continued from the second checkpoint for 20 epochs on Unified21 v9, which adds the 210 hard negatives. To show what the hard negatives contribute, a control model (E11-control) continued from the same second checkpoint for 20 epochs on v8 with the same settings and seed.')
# --- 2.6 definitions
sub('The backend receives one photograph through','applies non-maximum suppression (NMS) at an intersection-over-union (IoU) threshold of 0.55.','applies non-maximum suppression (NMS) at an intersection-over-union (IoU) threshold of 0.55. Two further request parameters are kept for compatibility with earlier versions and do not change the result. The containment threshold is the share of a smaller box that must lie inside a larger one before the two are treated as nested; earlier versions used it to avoid counting a gunkan_nori box inside a complete gunkan. The adaptive fallback rescaled small images or repeated detection with other settings. The current version runs one detection pass and counts every retained box.')
sub('B2 is a recipe-based estimator.','B2 is a recipe-based estimator.','The application offers three energy estimators. B0 takes the energy of a complete piece directly from a food survey or composition table and is available only for classes with such an entry. B1 multiplies the reference mass of a piece by the energy density of the whole recipe. That density is derived from B2, so B1 and B2 give the same total. B2, the default and the only method used for the results, is a recipe-based estimator.')
sub('B2, the default and the only method','We set the ingredient masses','The FoodData Central entries for surf clam (FDC 174214, mixed clam species, raw, used as a proxy), crab (174205), octopus (174249), and shrimp (175180) were checked against the database, and Table 5 uses their values of 86, 83, 164, and 99 kcal/100 g. We set the ingredient masses')
# --- 2.7
K='To obtain accuracy and response-time figures'
sub(K,'confidence 0.30, NMS IoU 0.55, containment threshold 0.40, recipe method B2, and the adaptive fallback enabled, as in Section 2.7.2.','confidence 0.30, NMS IoU 0.55, and recipe method B2, as in Section 2.7.2.')
sub(K,'Calorie accuracy is defined here as 100% minus MAPE','Energy agreement is defined here as 100% minus MAPE')
sub('We ran E11-B on the three negative sets','We ran E11-B on the three negative sets','We ran E11-B and E11-control on the three negative sets')
# --- 3.1.2
K='On the internal test set, E11-B reached'
sub(K,'Validation precision and mAP50 were lower than on the test set.','Validation F1 and mAP50 were lower than on the test set, mainly because of the two torched salmon classes. They make up two of the 21 classes averaged on validation data, where their annotations are inconsistent (Section 3.2.2). Without them F1 is 95.02% on validation data (19 classes) and 95.31% on test data (18 classes). The two sets also differ in content. gunkan_nori is the only class with no instance in the test set, so test averages cover 20 classes. E11-control, trained without hard negatives, reached a test F1 of 95.03%, so the hard negatives did not improve box-level results.')
whole('Figure 5 shows the validation precision-recall curves','Figure 5 shows the validation precision-recall curves and the change in F1 with the confidence threshold. The F1 curve peaks at 0.89, whereas Table 6 gives 90.54%. The curve averages the F1 of the single classes, and Table 6 computes F1 from the class means of precision and recall. The difference comes from classes with unbalanced precision and recall. The largest problem involves the two torched salmon classes (Figure 6). Of 23 annotated aburi_salmon_nigiri pieces, 22 were predicted as aburi_salmon_nigiri_mayo and one was correct, a recall of 0.043. The validator reports 0.087 (two of 23) for the same class because it matches each class separately and at another confidence threshold, so a piece can count as found although a box of the other class scored higher. The precision of aburi_salmon_nigiri_mayo was 0.303. The second notable confusion is tilapia_nigiri: eight of 67 validation pieces (12%) were predicted as gunkan_nori and three as capelin_roe_gunkan, and the recall of the class was 0.716.')
K='Scored under the protocol of Section 2.4.3'
tail(K,' Repeating the complete E11-B training on v10 pointed the same way (Table 6): F1 fell from 94.55% to 92.24%, mAP50 from 96.83% to 96.58%, and mAP50-95 from 76.29% to 74.92%. Precision changed most, from 95.15% to 90.97%. Private classes lost 4.3 points of mAP50-95 on average, while public classes gained 1.5 points, mostly from plain_inari. This comparison rests on one seed.')
t=tables()[6][0];R=rows(t);v,te=R[1],R[2]
new=R[0]+fill(v,['Validation (549 images), E11-B','90.24','90.85','90.54','92.68','76.80'])+fill(te,['Internal test (484 images), E11-B','95.15','93.96','94.55','96.83','76.29'])
new+=fill(R[3],['Internal test, one image per source, E11-B (214 images; mean ± SD of 20 draws)']+[ptext(c) for c in cells(R[3])[1:]])
new+=fill(te,['Validation (549 images), E11-control (v8, no hard negatives)','86.34','94.40','90.19','92.76','76.61'])
new+=fill(te,['Internal test (484 images), E11-control (v8, no hard negatives)','95.61','94.46','95.03','97.12','76.61'])
new+=fill(te,['Internal test (484 images), E11-B retrained on v10 (gap 30)','90.97','93.55','92.24','96.58','74.92'])
# keep the original last row (bottom border) last
rr=rows(new);last=rr[3];rr=rr[:3]+rr[4:];rr.append(last);body=''.join(rr)
s=t.index(R[0]);puttable(6,t[:s]+body+t[t.rindex('</w:tr>')+7:])
sub('Table 6. ','Box-level performance of E11-B (%)','Box-level performance of E11-B, the control without hard negatives, and E11-B retrained on v10 (%)')
# --- 3.1.3
K='Table 9 reports the negative-photograph diagnostic'
whole(K,'Table 9 reports the negative-photograph diagnostic for E11-B and for the control trained without hard negatives. E11-B left every development photograph without a gunkan_nori box. On the historical and new sets, it falsely detected gunkan_nori in six of 15 and three of six photographs. The four false boxes on the new set added 134.44 kcal and the six on the historical set added 201.66 kcal. The control gave false gunkan_nori boxes in one development photograph and in the same number of historical and new photographs as E11-B, with five boxes instead of four on the new set. Repeating the test at the application threshold of 0.30 left the gunkan_nori counts of E11-B unchanged.')
t=tables()[9][0];R=rows(t);ctl=[['Development (n = 6)','E11-control','1','1','33.61','3','234.45'],['Historical (n = 15)','E11-control','6','6','201.66','8','282.36'],['New (n = 6)','E11-control','3','5','168.05','5','536.63']]
body=R[0]
for i in range(3):body+=fill(R[1],ctl[i])+ (R[i+1] if i<2 else R[3])
s=t.index(R[0]);puttable(9,t[:s]+body+t[t.rindex('</w:tr>')+7:])
# --- Table 10 / 14
t=tables()[10][0];R=rows(t)
for i,vv in((3,'72.55'),(4,'54.10')):
    cs=[ptext(c) for c in cells(R[i])];assert cs[3]=='–',cs;cs[3]=vv;t=t.replace(R[i],fill(R[i],cs))
puttable(10,t)
t=tables()[14][0];R=rows(t);k=[r for r in R if ptext(r).startswith('Exact class counts')];assert len(k)==1;t=t.replace(k[0],'')
k=[r for r in R if ptext(r).startswith('Calorie accuracy')][0];t=t.replace(k,fill(k,['Energy agreement (100% minus MAPE)']+[ptext(c) for c in cells(k)[1:]]));puttable(14,t)
# --- figures 9, 10
sub('Figure 9 shows the interface before upload','Figure 9 shows the interface before upload and the input photograph 0344.','Figure 9 shows the interface before upload and the input photograph 0344. The interface text was translated from Indonesian for this figure.')
sub('is shown in Figure 10','The application output with boxes and the energy summary is shown in Figure 10','The boxes and the exported energy record are shown in Figure 10')
# --- 3.1.7
sub('3.1.7.','Detection accuracy, calorie accuracy, and response time','Detection accuracy, energy agreement, and response time')
K='Table 14 states the accuracy of the exported record'
sub(K,'Calorie accuracy, defined as 100% minus MAPE, was 84.57%','Energy agreement, defined as 100% minus MAPE, was 84.57%')
sub(K,'Private images reached a calorie accuracy of 90.87% against 82.05% for public images, but a lower share of exact class counts (54.10% against 72.55%).','Energy agreement was 90.87% for private images and 82.05% for public images. Exact-count rates are given in Table 10.')
# --- 3.2
K='The five objectives can be answered briefly.'
sub(K,'its record reached a calorie accuracy of 84.57%','its record reached an energy agreement of 84.57% with the annotation-based record')
sub('The two torched salmon classes need separate handling.','Each substitution between them shifts the record by 27.20 kcal, or about half a piece of plain salmon nigiri.','Each substitution between them shifts the record by 27.20 kcal, or about half a piece of plain salmon nigiri. The annotations explain much of the confusion. In private frames 0 to 116, what appears to be one and the same nigiri with a mayonnaise pattern is labeled with mayonnaise in 31 frames and without it in 30, and all 23 validation annotations of aburi_salmon_nigiri come from this part of the recording. The low validation recall therefore reflects inconsistent labels at least as much as a weakness of the detector.')
K='One possible reason is how the negatives were made.'
m=find('E11-B produced no false gunkan_nori box on the development set')
tail('E11-B produced no false gunkan_nori box on the development set',' Compared with the control, the hard negatives removed one false gunkan_nori box on the development set and one on the new set, and none on the historical set, while test F1 was 0.48 points lower. With one training run per model, this does not show a reliable benefit of the synthetic hard negatives.')
tail('The diagnostic also shows that a single-class view',' The confusion of tilapia_nigiri with gunkan_nori on validation data (12%) points to a related cue. The confused pieces we inspected have a dark glazed topping crossed by a band of nori, and dark nori around a pale base is also what the synthetic gunkan_nori images show. Each such error changes the record by 5.83 kcal, from 39.44 to 33.61 kcal, so it affects the class counts more than the energy total.')
sub('The sensitivity analysis (Table 8, Figures 7 and 8)','The original split and v10 both describe new frames from one session, and the v10 figures are the more conservative of the two.','E11-B retrained on v10 lost 2.3 points of F1 and 1.4 points of mAP50-95. The original split and v10 both describe new frames from one session, and the v10 figures are the more conservative of the two. For public images the scene matches of Section 2.4.3 show a similar limit, which v10 does not address. The analysis limits leakage between neighboring private frames; it does not remove it.')
whole('A further threat concerns the definition of class 14.','A further threat concerns the definition of class 14. The recipe table and the synthetic positives treat gunkan_nori as an untopped rice and nori cup. The private annotations under this label, including the 34 validation instances, show one gunkan with a creamy topping, and the hard negatives teach the detector that other topped gunkan are background. The training signals for this class therefore disagree. A visual audit of the private frames also found three training frames in which the label sits on a torched salmon nigiri and eight in which the topped gunkan is visible but not annotated. Validation recall for this class and its recipe energy of 33.61 kcal may refer to different foods. The class should be redefined and relabeled, and its metrics re-estimated, before any class-specific claim is made.')
sub('3.2.7.','Detection and calorie accuracy in percentages','Energy agreement in percentages')
delete('Table 14 puts the earlier error counts into percentages')
whole('A calorie accuracy of 84.57% needs to be read','The energy agreement of 84.57% describes how closely the record follows the annotated pieces. It is not the accuracy of the calories in the food, which would also include errors in the ingredient masses (Section 3.2.5). It also hides a skewed distribution. The median absolute percentage error was 0%, yet only 71.50% of images were within 10% of the reference, because a minority of plates carry large relative errors. Plate size explains the difference between sources: public plates hold about two pieces, so one extra or missing box changes the total by about half, whereas private plates hold about ten. Piece precision in Table 14 is lower than precision in Table 6 because Table 14 pools all pieces at a confidence of 0.30, while Table 6 averages over classes at the validator’s operating point.')
K='The study has seven main limitations.'
sub(K,'and public images could not be given a gap because their capture order is unknown.','and public images could not be given a gap because their capture order is unknown; about half of the public test photographs share a scene with a training or validation photograph.')
sub(K,'An audit of the nutrition table also identified four ingredient mappings (surf clam, crab, octopus, and cooked shrimp) whose source identifiers need correction.','The surf clam value is a proxy from mixed clam species.')
# --- conclusion
whole('This study built Sushi AI, which turns one sushi photograph','This study built Sushi AI, which turns one sushi photograph into a record of classes, piece counts, and recipe-based energy, and tested it at the box level, at the record level, and as a running service. E11-B reached 94.55% F1 and 96.83% mAP50 on internal test images, and 92.24% and 96.58% when it was retrained with a wider gap between training and evaluation frames. At the record level, 67.29% of source photographs had the exact count in every class, and energy agreement with the annotation-based record was 84.57% (100% minus MAPE). Extra and missing boxes moved the energy far more than wrong classes did, and false gunkan_nori boxes still appeared on real negative photographs. The contribution is an evaluation that follows each detection into the exported record, where every energy value can be traced to a box, a class, and a recipe. Studies of food recognition for dietary logging should therefore report per-image count and energy errors together with mAP. In practice the output is a first draft for a person to check, and other systems can obtain it through one HTTP endpoint with a median response of 56.8 ms. Use for diet or audit purposes first needs weighed servings, consistent labels for the gunkan and torched salmon classes, and tests in other restaurants with real users.')
delete('The part that carries over to other systems is the endpoint.');delete('None of these uses was tested here.')
# --- references 21, 22 (visible text + embedded Zotero item data)
def refpara(n,authors,title,journal,rest):
    global x;h=[m for m in paras() if ptext(m[0]).startswith(f'[{n}]')and 'Available' in ptext(m[0])];assert len(h)==1;p=h[0][0]
    rs=re.findall(r'<w:r>.*?</w:r>',p,flags=re.S);rpr=re.search(r'<w:rPr>.*?</w:rPr>',rs[1],flags=re.S)[0]
    run=lambda t,i=0:'<w:r>'+(rpr.replace('<w:color','<w:i/><w:color',1) if i else rpr)+f'<w:t xml:space="preserve">{esc(t)}</w:t></w:r>'
    a=p.index(rs[1]);assert 'fldChar' not in p
    x=x[:h[0].start()]+p[:a]+run(f'{authors}, “{title},” ')+run(journal,1)+run(rest)+'</w:p>'+x[h[0].end():]
refpara(21,'N. K. Fukagawa, K. McKillop, P. R. Pehrsson, A. Moshfegh, J. Harnly, and J. Finley','USDA’s FoodData Central: what is it and why is it needed today?'.rstrip(),'The American Journal of Clinical Nutrition',', vol. 115, no. 3, pp. 619–624, Mar. 2022, doi: 10.1093/ajcn/nqab397.')
refpara(22,'T. Watanabe and R. Kawai','Advances in food composition tables in Japan–Standard Tables Of Food Composition in Japan – 2015 – (Seventh Revised Edition)','Food Chemistry',', vol. 238, pp. 16–21, 2018, doi: 10.1016/j.foodchem.2017.05.062.')
x=x.replace('needed today?,”','needed today?”')
def au(l):return [dict(family=f,given=g) for g,f in l]
D={'WA4BCCI9':dict(id=21,type='article-journal',author=au([('Naomi K','Fukagawa'),('Kyle','McKillop'),('Pamela R','Pehrsson'),('Alanna','Moshfegh'),('James','Harnly'),('John','Finley')]),issued={'date-parts':[[2022,3]]},title='USDA’s FoodData Central: what is it and why is it needed today?',volume='115',issue='3',page='619-624',DOI='10.1093/ajcn/nqab397',**{'container-title':'The American Journal of Clinical Nutrition'}),
'6WZYIBTB':dict(id=22,type='article-journal',author=au([('Tomoko','Watanabe'),('Ryoko','Kawai')]),issued={'date-parts':[[2018]]},title='Advances in food composition tables in Japan–Standard Tables Of Food Composition in Japan – 2015 – (Seventh Revised Edition)',volume='238',page='16-21',DOI='10.1016/j.foodchem.2017.05.062',**{'container-title':'Food Chemistry'})}
IT=re.compile(r'(<w:instrText[^>]*>)([^<]*)(</w:instrText>)');n=0
for key,item in D.items():
    ms=list(IT.finditer(x));e=[i for i,m in enumerate(ms) if key in m[2]];assert len(e)==1
    b=e[0]
    while 'ADDIN ZOTERO_ITEM' not in ms[b][2]:b-=1
    s=html.unescape(''.join(m[2] for m in ms[b:e[0]+1]));pre,js=s[:s.index('{')],s[s.index('{'):];j=json.loads(js.strip());assert len(j['citationItems'])==1
    j['citationItems'][0]=dict(id=item['id'],itemData=item);ns=pre+json.dumps(j,ensure_ascii=False)+' '
    for i in range(e[0],b-1,-1):
        m=ms[i];x=x[:m.start(2)]+(html.escape(ns) if i==b else '')+x[m.end(2):]
    n+=1
assert n==2
sub('B2, the default and the only method','(for example, 130 kcal/100 g for cooked rice)','(for example, 130 kcal/100 g for cooked rice; October 2026 release), described in')
sub('B2, the default and the only method','described in [21]','described in [21]')
sub('B2, the default and the only method','comes from the Standard Tables of Food Composition in Japan [22]','comes from item 09004 of the Standard Tables of Food Composition in Japan (8th revised edition, 2023 supplement); the structure of these tables is described in [22]')
# --- images
old='cx="4846320" cy="3258581"';assert x.count(old)>=1;x=x.replace(old,'cx="5212080" cy="2886570"')
t=ptext(x);assert 'alorie accuracy' not in t,[t[m.start()-60:m.end()+40] for m in re.finditer('alorie accuracy',t)]
media={'word/media/image8.png':'../media/fig9_en.png','word/media/image9.png':'/run/media/salahudin/New Volume/github/analisi_for_research_2/backend/reports/e11b_app_evidence/figure7/figure7_0344.png'}
import xml.dom.minidom;xml.dom.minidom.parseString(x.encode())
with zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as o:
    for i in z.infolist():
        o.writestr(i,x.encode() if i.filename=='word/document.xml' else open(media[i.filename],'rb').read() if i.filename in media else z.read(i.filename))
print('ok',len(x))
