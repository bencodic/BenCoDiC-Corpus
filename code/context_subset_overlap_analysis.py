#!/usr/bin/env python3
"""Paired subgroup analysis and deterministic duplicate audit of BenCoDiC.
Uses published corpus/splits and private original predictions/annotation records.
Outputs aggregate CSVs only. Exact normalization: NFKC, casefold, collapse whitespace.
Near duplicates: distinct normalized texts >=20 Unicode code points, Jaccard
similarity of sets of character 4-grams >=0.85, exhaustive via prefix filter.
"""
import argparse, collections, itertools, math, random, re, unicodedata, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

MODELS={'csebuetnlp/banglabert':'BanglaBERT','sagorsarker/bangla-bert-base':'Bangla-Bert-Base','csebuetnlp/banglishbert':'BanglishBERT','ai4bharat/IndicBERTv2-MLM-only':'IndicBERT v2','google-bert/bert-base-multilingual-uncased':'mBERT','xlm-roberta-base':'XLM-R-base'}
SPLITS=(0,42,85)
RUNS=(7,12,51)
SETTINGS=('context_free','context')
LABELS={'not bully':0,'bully':1}
TNUM,TDEN=85,100
Q=4
MIN_LENGTH=20

def check(cond,msg):
    if not cond: raise ValueError(msg)

def read_frame(p, cols):
    if Path(p).suffix.lower() in ('.xlsx','.xlsm'):
        return pd.read_excel(p,usecols=cols)
    return pd.read_csv(p,usecols=cols,keep_default_na=False)

def normalized(s):
    return ' '.join(unicodedata.normalize('NFKC',str(s)).casefold().split())

def load_corpus(p,splitfile):
    c=read_frame(p,['slno','contentId','contentType','text','grandparentSlno','bullyLabel'])
    check(len(c)==50250 and c.slno.is_unique,'Corpus size or serial IDs')
    c=c.set_index('slno').sort_index()
    check(c.contentType.isin(['caption','comment','reply']).all(),'Unexpected content type')
    caps=c[c.contentType.eq('caption')]
    check(len(caps)==100 and caps.contentId.is_unique,'Caption video IDs')
    c['videoId']=c.grandparentSlno.map(caps.contentId)
    c['label']=c.bullyLabel.map(LABELS)
    check(c.videoId.notna().all() and c.label.notna().all(),'Missing video or label')
    check(c.text.notna().all(),'Missing text')
    c['norm']=c.text.map(normalized)
    check(c.norm.ne('').all(),'Empty normalized text')
    s=pd.read_csv(splitfile)
    check(set(s.splitSeed)==set(SPLITS) and not s.duplicated(['splitSeed','videoId']).any(),'Split keys')
    partitions={}
    for k in SPLITS:
        v=s[s.splitSeed.eq(k)].set_index('videoId').partition
        check(set(v.index)==set(c.videoId) and v.value_counts().to_dict()=={'train':60,'validation':20,'test':20},f'Split {k} invalid')
        partitions[k]=c.videoId.map(v)
    return c,partitions

def load_changes(c,l1,l2):
    a=read_frame(l1,['slno','annotator1','annotator2','annotator3','level1Majority'])
    b=read_frame(l2,['slno','annotator1','annotator2','annotator3','level2Majority'])
    for k,df in [('level1Majority',a),('level2Majority',b)]:
        check(df.slno.is_unique and set(df.slno)==set(c.index),f'{k}: different keys')
        check(df[['annotator1','annotator2','annotator3',k]].isin(set(LABELS)).all().all(),f'{k}: invalid label')
        y=(df[['annotator1','annotator2','annotator3']].eq('bully').sum(axis=1)>=2).map({True:'bully',False:'not bully'})
        check(y.eq(df[k]).all(),f'{k}: stored majority mismatch')
    aa=a.set_index('slno').level1Majority.reindex(c.index)
    bb=b.set_index('slno').level2Majority.reindex(c.index)
    check(bb.eq(c.bullyLabel).all(),'Level-2 majority differs from released label')
    mask=aa.ne(bb)
    check(mask.sum()==3280,'Unexpected number of revised labels')
    return mask

def near_pairs(texts):
    """Exact Jaccard threshold join on unique eligible text strings.
    A similar pair must have a common token in both frequency-ordered prefixes:
    prefix length |A| - ceil(t*|A|) + 1. Use Jaccard size lower bound and
    calculate actual intersections for all candidate pairs. No LSH approximation.
    """
    sets={i:{s[j:j+Q] for j in range(len(s)-Q+1)} for i,s in enumerate(texts) if len(s)>=MIN_LENGTH}
    freq=collections.Counter(g for gs in sets.values() for g in gs)
    postings=collections.defaultdict(list)
    pairs=[]
    for i,gs in sorted(sets.items(),key=lambda it:(len(it[1]),it[0])):
        size=len(gs)
        prefix=sorted(gs,key=lambda g:(freq[g],g))[:size-(TNUM*size+TDEN-1)//TDEN+1]
        cands=set()
        minsize=(TNUM*size+TDEN-1)//TDEN
        for g in prefix:
            for j in postings[g]:
                if len(sets[j])>=minsize:
                    cands.add(j)
        for j in cands:
            intersection=len(gs & sets[j])
            if TDEN*intersection>=TNUM*(size+len(sets[j])-intersection):
                pairs.append((i,j))
        for g in prefix:
            postings[g].append(i)
    return pairs,len(sets)

def audit_overlap(c,partitions):
    texts=sorted(set(c.norm))
    ids={s:i for i,s in enumerate(texts)}
    u=c.norm.map(ids).to_numpy()
    pairs,eligible=near_pairs(texts)
    print('Normalized distinct texts',len(texts),'near pairs',len(pairs),'eligible distinct',eligible,flush=True)
    # Verify exhaustive prefix join against a small deterministic brute-force sample.
    rng=random.Random(42)
    sample=sorted(rng.sample(range(len(texts)),min(300,len(texts))))
    sampletexts=[texts[i] for i in sample]
    got={frozenset((sample[i],sample[j])) for i,j in near_pairs(sampletexts)[0]}
    expected={frozenset((i,j)) for i,j in itertools.combinations(sample,2)
              if len(texts[i])>=MIN_LENGTH and len(texts[j])>=MIN_LENGTH
              and _jaccard_at_least(texts[i],texts[j])}
    check(got==expected,'Prefix join self-test failed')
    near=collections.defaultdict(set)
    for i,j in pairs:
        near[i].add(j); near[j].add(i)
    rows=[]; masks={}
    for split,part in partitions.items():
        for src,tgt in [('train','validation'),('train','test'),('validation','test'),('train+validation','test')]:
            srcmask=part.isin(src.split('+')).to_numpy()
            tgtmask=part.eq(tgt).to_numpy()
            source=set(u[srcmask])
            target=set(u[tgtmask])
            exact=source&target
            nearhit={i for i in target if not near[i].isdisjoint(source)}
            n= int(tgtmask.sum())
            em=tgtmask & np.isin(u,list(exact))
            nm=tgtmask & np.isin(u,list(nearhit))
            nearonly=nm & ~em
            combined=em|nm
            # normalized exact takes priority; near_any may overlap exact.
            rows.append(dict(split_seed=split,source=src,target=tgt,target_n=n,
                exact_n=int(em.sum()),exact_pct=100*em.sum()/n,
                near_nonidentical_any_n=int(nm.sum()),near_only_n=int(nearonly.sum()),
                near_only_pct=100*nearonly.sum()/n,any_overlap_n=int(combined.sum()),
                any_overlap_pct=100*combined.sum()/n,no_overlap_n=n-int(combined.sum()),
                no_overlap_pct=100*(n-int(combined.sum()))/n,
                eligible_target_n=int((tgtmask & c.norm.str.len().ge(MIN_LENGTH).to_numpy()).sum())))
            if src=='train+validation' and tgt=='test':
                masks[split]=pd.Series(tgtmask & ~combined,index=c.index)
    # corpus-level diagnostics separate from across-split counts
    counts=c.norm.value_counts()
    global_counts=dict(records=len(c),distinct_content_ids=c.contentId.nunique(),missing_content_ids=int(c.contentId.isna().sum()),
        raw_distinct_texts=c.text.nunique(),normalized_distinct_texts=len(texts),
        normalized_text_groups_repeated=int((counts>=2).sum()),
        records_in_repeated_normalized_groups=int(counts[counts>=2].sum()),
        excess_normalized_records=len(c)-len(texts),
        normalized_texts_in_multiple_videos=int((c.groupby('norm').videoId.nunique()>1).sum()),
        distinct_texts_eligible_for_near_match=eligible,distinct_near_text_pairs=len(pairs))
    return pd.DataFrame(rows),masks,global_counts

def _jaccard_at_least(a,b):
    x={a[j:j+Q] for j in range(len(a)-Q+1)}
    y={b[j:j+Q] for j in range(len(b)-Q+1)}
    return TDEN*len(x&y)>=TNUM*len(x|y)

def macro_f1(ct):
    tn,fp,fn,tp=map(int,ct)
    return ((2*tn/(2*tn+fp+fn) if 2*tn+fp+fn else 0)+(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0))/2

def pred_sources(archive,extra,exclusions):
    seen=set()
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            if info.filename in exclusions:
                seen.add(info.filename); continue
            if info.is_dir() or not info.filename.lower().endswith('.csv'):continue
            with z.open(info) as f:
                yield info.filename,f
    check(seen==set(exclusions),'Requested excluded ZIP member not present')
    for p in extra:
        with open(p,'rb') as f:
            yield p,f

def evaluate(c,partitions,changes,clean_masks,preds,extra,exclusions,metricsfile):
    expected=set(itertools.product(MODELS.values(),SETTINGS,SPLITS,RUNS))
    metrics=pd.read_csv(metricsfile)
    metrics['model']=metrics.model.map(lambda m:MODELS.get(m,m))
    ref=metrics.set_index(['model','setting','split_seed','run_seed'])
    check(set(ref.index)==expected and ref.index.is_unique,'Metrics keys invalid')
    rows=[]; seen=set()
    for name,source in pred_sources(preds,extra,exclusions):
        wanted=['model','setting','split_seed','run_seed','slno','videoGroupId','y_true','y_pred','contentType','bullyLabel']
        d=pd.read_csv(source,usecols=lambda col:col in wanted)
        if 'slno' not in d:
            raise ValueError(f'Summary-only input must be explicitly excluded: {name}')
        check(set(wanted).issubset(d.columns),f'Missing columns {name}')
        for k in wanted[:4]:check(d[k].nunique()==1,f'Nonconstant {k} in {name}')
        key=(MODELS.get(d.model.iloc[0],d.model.iloc[0]),d.setting.iloc[0],int(d.split_seed.iloc[0]),int(d.run_seed.iloc[0]))
        check(key in expected and key not in seen,f'Duplicate/unexpected {key}')
        seen.add(key)
        model,setting,split,run=key
        check(d.slno.is_unique and set(d.slno)==set(c.index[partitions[split].eq('test')]),f'Incorrect test IDs {name}')
        v=c.loc[d.slno]
        check(np.array_equal(d.videoGroupId,v.grandparentSlno) and np.array_equal(d.y_true,v.label)
              and np.array_equal(d.contentType,v.contentType) and np.array_equal(d.bullyLabel,v.bullyLabel),f'Test labels or video/context mismatch {name}')
        check(d.y_pred.isin([0,1]).all(),f'Invalid predictions {name}')
        code=2*d.y_true.to_numpy()+d.y_pred.to_numpy()
        full=np.bincount(code,minlength=4)
        check(int(full.sum())==int(ref.loc[key,'test_samples']) and abs(macro_f1(full)-ref.loc[key,'macro_f1'])<=.00005001,f'Metrics mismatch: {name}')
        for subgroup,mask in [('all',np.ones(len(d),dtype=bool)),('replies',v.contentType.eq('reply').to_numpy()),
              ('level2_changed',changes.loc[d.slno].to_numpy()),('no_text_overlap',clean_masks[split].loc[d.slno].to_numpy())]:
            counts=np.bincount(code[mask],minlength=4); tn,fp,fn,tp=map(int,counts)
            n=int(counts.sum())
            check(n>0 and tn+fp>0 and fn+tp>0,f'Empty or single-label subset {subgroup} {key}')
            rows.append(dict(model=model,setting=setting,split_seed=split,run_seed=run,subset=subgroup,
                n=n,not_bully_n=tn+fp,bully_n=fn+tp,tn=tn,fp=fp,fn=fn,tp=tp,macro_f1=macro_f1(counts)))
    check(seen==expected,f'Missing {expected-seen}')
    runs=pd.DataFrame(rows).sort_values(['subset','model','split_seed','run_seed','setting'])
    summary=[]
    for (sub,model),g in runs.groupby(['subset','model']):
        p=g.pivot(index=['split_seed','run_seed'],columns='setting',values='macro_f1')
        check(len(p)==9 and p.notna().all().all(),'Pairs')
        delta=p.context-p.context_free
        summary.append(dict(subset=sub,model=model,n_pairs=len(p),context_free_mean=p.context_free.mean(),context_free_sd=p.context_free.std(ddof=1),
            context_mean=p.context.mean(),context_sd=p.context.std(ddof=1),mean_delta=delta.mean(),sd_delta=delta.std(ddof=1),mean_delta_pp=100*delta.mean(),positive_pairs=int((delta>0).sum())))
    sizes=runs[['subset','split_seed','n','not_bully_n','bully_n']].drop_duplicates()
    check(len(sizes)==len(SPLITS)*4,'Test sizes vary by run/model')
    return runs,pd.DataFrame(summary),sizes.sort_values(['subset','split_seed'])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['corpus','splits','output-dir']:
        p.add_argument('--'+name,required=True)
    for name in ['level1','level2','predictions','metrics']:
        p.add_argument('--'+name)
    p.add_argument('--overlap-only',action='store_true',help='Reproduce the duplicate audit from public corpus and splits alone')
    p.add_argument('--extra-predictions',nargs='*',default=[])
    p.add_argument('--exclude-zip-member',action='append',default=[])
    a=p.parse_args()
    o=Path(a.output_dir);o.mkdir(parents=True,exist_ok=True)
    c,partitions=load_corpus(a.corpus,a.splits)
    print('Corpus and split assignments validated',flush=True)
    overlap,masks,diagnostics=audit_overlap(c,partitions)
    overlap.to_csv(o/'bencodic_text_overlap_by_split.csv',index=False,float_format='%.6f')
    pd.DataFrame([diagnostics]).to_csv(o/'bencodic_text_overlap_corpus_summary.csv',index=False)
    print(overlap.to_string(index=False),flush=True)
    if a.overlap_only:
        return
    check(all([a.level1,a.level2,a.predictions,a.metrics]),'Full analysis requires level1, level2, predictions and metrics')
    changes=load_changes(c,a.level1,a.level2)
    print('Label histories validated',flush=True)
    runs,summary,sizes=evaluate(c,partitions,changes,masks,a.predictions,a.extra_predictions,a.exclude_zip_member,a.metrics)
    runs.to_csv(o/'bencodic_context_subset_run_results.csv',index=False,float_format='%.10f')
    summary.to_csv(o/'bencodic_context_subset_summary.csv',index=False,float_format='%.10f')
    sizes.to_csv(o/'bencodic_context_subset_sizes.csv',index=False)
    print(sizes.to_string(index=False),flush=True)
    print(summary.to_string(index=False),flush=True)

if __name__=='__main__':
    main()
