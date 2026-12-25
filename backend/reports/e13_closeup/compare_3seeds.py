"""Mean of three training runs per detector, and paired bootstrap over test photographs. Run from backend/."""
import json,numpy as np
A='reports/gunkan_nori_audit_20261223/evaluation/';E='reports/e13_closeup/evaluation/';S=(42,123,2026)
M={'E12':[A+f'E12_seed{s}.json' for s in S],'11s_v12':[E+f'yolo11s_v12_seed{s}.json' for s in S],'11s_v13':[E+f'yolo11s_v13_seed{s}.json' for s in S]}
D={k:[json.load(open(f)) for f in v] for k,v in M.items()}
def row(d):
    o=d['records']['one_per_source'];r={k:d['box']['test'][k] for k in('F1','mAP50','mAP50_95')}
    r.update({k:o[k] for k in('exact_total','exact_class','kcal_mae','mape','total_diff_pct','tp','extra','miss','sub')})
    for g in('private','public'):
        for k in('exact_class','kcal_mae','mape'):r[g+'_'+k]=d['records'][g][k]
    t=d['topping']['real'];r['ext_found']=sum(v.get('found',0) for v in t.values());r['ext_extra_gunkan']=t['_'].get('extra_gunkan',0);r['neg_boxes']=sum(len(x['boxes']) for x in d['negative'])
    r['kcal_0344 (ref 221.6)']=[v for k,v in d['records']['images'].items() if '0344' in k][0]['kcal_pred']
    return r
R={k:[row(x) for x in v] for k,v in D.items()}
for m in R['E12'][0]:print(f'{m:22}',*[f"{k}: {np.mean([x[m] for x in v]):7.2f}±{np.std([x[m] for x in v],ddof=1):5.2f} {[round(x[m],1) for x in v]}" for k,v in R.items()],sep=' | ')
seen=set();K=[]
for k in sorted(D['E12'][0]['records']['images']):
    s=D['E12'][0]['records']['images'][k]['source']
    if s not in seen:seen.add(s);K.append(k)
rng=np.random.default_rng(0)
def P(m,f):return np.array([[f(d['records']['images'][k]) for k in K] for d in D[m]],float).mean(0)
for n,f in(('exact_class %',lambda r:100*r['class_match']),('kcal_mae',lambda r:abs(r['kcal_pred']-r['kcal_gt']))):
    for m in('11s_v12','11s_v13'):
        x=P(m,f)-P('E12',f);b=x[rng.integers(0,len(x),(10000,len(x)))].mean(1);print(n,m,'- E12, n =',len(x),round(x.mean(),2),'95% CI',np.percentile(b,[2.5,97.5]).round(2))
