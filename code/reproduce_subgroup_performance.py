#!/usr/bin/env python3
"""Reproduce BenCoDiC descriptive subgroup summaries without model retraining.

Compute from the original 108 prediction files (requires the corpus and split CSV):
    python reproduce_subgroup_performance.py --predictions all_splits_runs.zip --extra-predictions BanglishBERT_context_free_split_42_seed_51_test_predictions_7994.csv mBERT_context_free_split_0_run_51_test_predictions_7988.csv --corpus bencodic-corpus.xlsx --splits benchmark_splits.csv --outdir results
Reproduce from aggregate counts alone (no individual predictions needed):
    python reproduce_subgroup_performance.py --counts results/bencodic_subgroup_run_counts.csv --outdir results
Dependencies: pandas, numpy; openpyxl only for Excel input.

Each subgroup is defined by source-video topic/channel, target text language or
content type. These attributes are not commenter demographics or affiliations.
No test predictions, raw text, or account identifiers are written to outputs.
Reported scores are arithmetic means over matched runs in represented splits
and, for the overall model summary, equally across the six models.
"""
import argparse
from pathlib import Path
import zipfile
import numpy as np
import pandas as pd

MODELS = {
    "csebuetnlp/banglabert": "BanglaBERT",
    "sagorsarker/bangla-bert-base": "Bangla-Bert-Base",
    "csebuetnlp/banglishbert": "BanglishBERT",
    "ai4bharat/IndicBERTv2-MLM-only": "IndicBERT v2",
    "google-bert/bert-base-multilingual-uncased": "mBERT",
    "xlm-roberta-base": "XLM-R-base",
}
SPLITS = (0,42,85)
SEEDS = (7,12,51)
SETTINGS = ("context_free","context")
DIMS = {"Political topic":"partyShortName","Source channel":"source_channel",
        "Language":"languageName","Content type":"contentType","Overall":"overall"}
MIN_PER_CLASS = 20
MIN_SPLITS = 2
KEY = ["model","setting","split_seed","run_seed","dimension","group"]
SUPPORT = ["distinct_test_instances","distinct_test_videos","represented_splits",
           "min_not_bully_per_present_split","min_bully_per_present_split","eligible"]

def build_counts(predictions, corpus, splits, extra_predictions=()):
    cols = ["slno","contentType","parentSlno","grandparentSlno","partyShortName",
            "title","languageName","bullyLabel","contentId"]
    if Path(corpus).suffix.lower() in {".xlsx",".xlsm"}:
        meta = pd.read_excel(corpus,usecols=cols)
    else:
        meta = pd.read_csv(corpus,usecols=cols)
    assert len(meta)==50250 and meta.slno.is_unique
    meta["videoGroupId"] = np.select(
        [meta.contentType.eq("caption"), meta.contentType.eq("comment")],
        [meta.slno,meta.parentSlno], default=meta.grandparentSlno).astype(int)
    cap = meta.loc[meta.contentType.eq("caption"),
                   ["slno","contentId","partyShortName","title"]].rename(
                   columns={"slno":"videoGroupId","contentId":"videoId","title":"source_channel"})
    assert len(cap)==100 and cap.videoGroupId.is_unique and cap.videoId.is_unique
    meta = meta.drop(columns=["title","partyShortName","contentId"]).merge(
        cap,on="videoGroupId",validate="many_to_one")
    meta["label"] = meta.bullyLabel.map({"not bully":0,"bully":1})
    meta["overall"] = "All"
    assert len(meta)==50250 and meta.label.notna().all()
    assert not meta[list(DIMS.values())].isna().any().any()
    s = pd.read_csv(splits)
    assert set(s.splitSeed)==set(SPLITS)
    assert not s.duplicated(["videoId","splitSeed"]).any()
    test = {}
    for split in SPLITS:
        ids = s.loc[(s.splitSeed==split)&s.partition.eq("test"),"videoId"]
        assert len(ids)==20
        test[split] = meta.loc[meta.videoId.isin(ids)].copy()
        assert test[split].videoGroupId.nunique()==20
    union = pd.concat(test.values()).drop_duplicates("slno")
    group_support = {}
    for dim,col in DIMS.items():
        for group in sorted(union[col].unique()):
            u = union.loc[union[col].eq(group)]
            supports = []
            for sp,t in test.items():
                sub = t.loc[t[col].eq(group)]
                n0 = int(sub.label.eq(0).sum()); n1 = int(sub.label.eq(1).sum())
                if n0+n1:
                    supports.append((sp,n0,n1))
            mn0 = min(x[1] for x in supports); mn1 = min(x[2] for x in supports)
            group_support[(dim,group)] = {
                "distinct_test_instances": len(u), "distinct_test_videos": u.videoGroupId.nunique(),
                "represented_splits": len(supports), "min_not_bully_per_present_split":mn0,
                "min_bully_per_present_split":mn1,
                "eligible": bool(len(supports)>=MIN_SPLITS and mn0>=MIN_PER_CLASS and mn1>=MIN_PER_CLASS)}
    seen = set()
    explicit_runs = set()
    rows = []
    with zipfile.ZipFile(predictions) as z:
        files = [(n,False) for n in extra_predictions]
        files += [(n,True) for n in z.namelist() if n.endswith(".csv") and "prediction" in n]
        for file,in_zip in files:
            p = pd.read_csv(z.open(file) if in_zip else file, usecols=["slno","videoGroupId","contentType","y_true","y_pred",
                                                "model","setting","split_seed","run_seed"])
            run = p[["model","setting","split_seed","run_seed"]].drop_duplicates()
            assert len(run)==1 and p.slno.is_unique, file
            rm,setting,sp,seed = run.iloc[0].tolist()
            model = MODELS[rm]; sp=int(sp); seed=int(seed)
            k=(model,setting,sp,seed)
            if in_zip and k in explicit_runs:
                print("Using explicitly supplied prediction file for", k, "instead of", file)
                continue
            assert k not in seen and setting in SETTINGS and sp in SPLITS and seed in SEEDS, k
            seen.add(k)
            if not in_zip:
                explicit_runs.add(k)
            t=test[sp]
            assert len(p)==len(t) and set(p.slno)==set(t.slno), file
            df=p.merge(t[["slno","videoGroupId","contentType","label",*list(DIMS.values())[:3],"overall"]].loc[:,lambda x:~x.columns.duplicated()],on="slno",validate="one_to_one",suffixes=("","_meta"))
            assert (df.videoGroupId==df.videoGroupId_meta).all(),file
            assert (df.contentType==df.contentType_meta).all(),file
            assert (df.y_true==df.label).all() and df.y_pred.isin([0,1]).all(), file
            df["TN"]=(df.y_true.eq(0)&df.y_pred.eq(0)).astype(int)
            df["FP"]=(df.y_true.eq(0)&df.y_pred.eq(1)).astype(int)
            df["FN"]=(df.y_true.eq(1)&df.y_pred.eq(0)).astype(int)
            df["TP"]=(df.y_true.eq(1)&df.y_pred.eq(1)).astype(int)
            for dim,col in DIMS.items():
                agg=df.groupby(col)[["TN","FP","FN","TP"]].sum()
                videos=df.groupby(col).videoGroupId.nunique()
                for (dimension,group), sup in group_support.items():
                    if dimension!=dim: continue
                    counts=agg.loc[group].to_dict() if group in agg.index else dict.fromkeys(["TN","FP","FN","TP"],0)
                    rows.append(dict(zip(KEY,[model,setting,sp,seed,dim,group])) |
                                {"test_videos_in_split":int(videos.get(group,0))} | sup | counts)
    expected = {(m,st,sp,se) for m in MODELS.values() for st in SETTINGS for sp in SPLITS for se in SEEDS}
    assert seen==expected, (len(seen),len(expected), expected-seen)
    out=pd.DataFrame(rows).sort_values(KEY)
    assert not out.duplicated(KEY).any()
    return out

def summarize(counts):
    # Counts are repeated for multiple seeds/models. Eligibility is based on
    # unique test membership per split, not on repeated predictions.
    assert not counts.duplicated(KEY).any()
    assert (counts[["TN","FP","FN","TP"]]>=0).all().all()
    for _,g in counts.groupby(["dimension","group","split_seed"]):
        assert (g.TN+g.FP).nunique()==1 and (g.TP+g.FN).nunique()==1
    assert len(counts[["model","setting","split_seed","run_seed"]].drop_duplicates())==108
    supp=counts[["dimension","group",*SUPPORT]].drop_duplicates()
    assert not supp.duplicated(["dimension","group"]).any()
    # Preserve unsupported groups in the summary but leave metrics blank.
    eligible = counts.eligible.astype(str).str.lower().eq("true")
    d=counts.loc[eligible & (counts[["TN","FP","FN","TP"]].sum(axis=1)>0)].copy()
    d["macro_f1"]=(2*d.TP/(2*d.TP+d.FP+d.FN)+2*d.TN/(2*d.TN+d.FP+d.FN))/2
    d["fnr"]=d.FN/(d.FN+d.TP)
    d["fpr"]=d.FP/(d.FP+d.TN)
    metrics=["macro_f1","fnr","fpr"]
    per_model=d.groupby(["dimension","group","model","setting"])[metrics].mean().reset_index()
    overall=per_model.groupby(["dimension","group","setting"])[metrics].mean().reset_index()
    overall["model"]="All six (equal-weight mean)"
    all_models=pd.concat([per_model,overall],ignore_index=True)
    long=all_models.pivot(index=["dimension","group","model"],columns="setting",values=metrics)
    long.columns=[f"{m}_{'cf' if s=='context_free' else 'fc'}" for m,s in long.columns]
    long=long.reset_index()
    long["macro_f1_gain_pp"]=100*(long.macro_f1_fc-long.macro_f1_cf)
    long["fnr_change_pp"]=100*(long.fnr_fc-long.fnr_cf)
    long["fpr_change_pp"]=100*(long.fpr_fc-long.fpr_cf)
    grid=supp.assign(_key=1).merge(pd.DataFrame({"model":[*MODELS.values(),"All six (equal-weight mean)"],"_key":1}),on="_key").drop(columns="_key")
    return grid.merge(long,on=["dimension","group","model"],how="left",validate="one_to_one").sort_values(["dimension","group","model"])

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--predictions");ap.add_argument("--extra-predictions",nargs="*",default=[]); ap.add_argument("--corpus");ap.add_argument("--splits");ap.add_argument("--counts")
    ap.add_argument("--outdir",default="results")
    a=ap.parse_args(); out=Path(a.outdir);out.mkdir(parents=True,exist_ok=True)
    if a.counts:
        if any([a.predictions,a.corpus,a.splits,a.extra_predictions]): ap.error("Choose --counts OR --predictions/--corpus/--splits.")
        counts=pd.read_csv(a.counts)
    else:
        if not all([a.predictions,a.corpus,a.splits]): ap.error("Provide all of --predictions, --corpus, --splits.")
        counts=build_counts(a.predictions,a.corpus,a.splits,a.extra_predictions)
        counts.to_csv(out/"bencodic_subgroup_run_counts.csv",index=False)
    summary=summarize(counts)
    summary.to_csv(out/"bencodic_subgroup_performance.csv",index=False,float_format="%.8f")
    cols=["dimension","group","distinct_test_instances","distinct_test_videos","represented_splits",
          "eligible","macro_f1_cf","macro_f1_fc","macro_f1_gain_pp","fnr_cf","fnr_fc","fpr_cf","fpr_fc"]
    print(summary.loc[summary.model.eq("All six (equal-weight mean)"),cols].to_string(index=False))
if __name__=="__main__": main()
