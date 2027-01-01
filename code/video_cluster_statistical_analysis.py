#!/usr/bin/env python3
"""Reproduce BenCoDiC video-cluster inference from original held-out predictions.

Requires numpy and pandas, and openpyxl for Excel corpus input.
Only aggregate results are written. Supports reproduction from released
video-level confusion counts or validation of the private prediction files. See --help. By default incomplete or inconsistent input is rejected.
"""
import argparse
import itertools
import json
from pathlib import Path
import sys
import zipfile

import numpy as np
import pandas as pd

MODEL_MAP = {
    "csebuetnlp/banglabert": "BanglaBERT",
    "sagorsarker/bangla-bert-base": "Bangla-Bert-Base",
    "csebuetnlp/banglishbert": "BanglishBERT",
    "ai4bharat/IndicBERTv2-MLM-only": "IndicBERT v2",
    "google-bert/bert-base-multilingual-uncased": "mBERT",
    "xlm-roberta-base": "XLM-R-base",
}
MODELS = list(MODEL_MAP.values())
SPLITS = (0, 42, 85)
RUNS = (7, 12, 51)
SETTINGS = ("context_free", "context")
KEYS = list(itertools.product(SPLITS, RUNS))
LABEL_MAP = {"not bully": 0, "bully": 1}
KEY_COLUMNS = ["model", "setting", "split_seed", "run_seed"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def as_int(s, name):
    x = pd.to_numeric(s, errors="raise")
    require(x.notna().all() and np.isfinite(x).all() and (x == np.floor(x)).all(),
            f"{name}: expected complete integer values")
    return x.astype("int64")


def one(s, field, name):
    require(s.notna().all() and s.nunique() == 1,
            f"{name}: {field} must be constant and nonmissing")
    return s.iloc[0]


def canonical_model(x):
    return MODEL_MAP.get(x, x)


def read_corpus(path):
    cols = ["slno", "contentId", "contentType", "parentSlno", "grandparentSlno", "bullyLabel"]
    x = (pd.read_excel(path, usecols=cols) if Path(path).suffix.lower() in (".xlsx", ".xlsm")
         else pd.read_csv(path, usecols=cols))
    for col in ("slno", "parentSlno", "grandparentSlno"):
        x[col] = as_int(x[col], f"corpus {col}")
    require(len(x) == 50250 and x.slno.is_unique, "Expected 50,250 unique corpus instances")
    require(x.contentType.isin(["caption", "comment", "reply"]).all(), "Invalid content type")
    caps = x.loc[x.contentType.eq("caption")].set_index("slno")
    require(len(caps) == 100 and caps.contentId.notna().all() and caps.contentId.is_unique,
            "Expected 100 unique source videos")
    c = x.set_index("slno")
    c["videoId"] = c.grandparentSlno.map(caps.contentId)
    require(c.videoId.notna().all(), "Grandparent must identify a source caption")
    require((caps.parentSlno == caps.index).all() and (caps.grandparentSlno == caps.index).all(),
            "Caption hierarchy mismatch")
    comments = c.loc[c.contentType.eq("comment")]
    require((comments.parentSlno == comments.grandparentSlno).all(), "Comment hierarchy mismatch")
    replies = c.loc[c.contentType.eq("reply")]
    require(replies.parentSlno.isin(comments.index).all(), "Reply parent must be a comment")
    require((replies.parentSlno.map(comments.grandparentSlno) == replies.grandparentSlno).all(),
            "Reply and parent have different source videos")
    c["label"] = c.bullyLabel.map(LABEL_MAP)
    require(c.label.notna().all(), "Unknown corpus label")
    return c


def read_splits(path, corpus):
    s = pd.read_csv(path, dtype={"videoId": str})
    s["splitSeed"] = as_int(s.splitSeed, "benchmark splitSeed")
    require(set(s.splitSeed) == set(SPLITS) and not s.duplicated(["splitSeed","videoId"]).any(),
            "Invalid benchmark split keys")
    require(s.partition.isin(["train", "validation", "test"]).all(), "Invalid partitions")
    tests = {}
    for split in SPLITS:
        d = s[s.splitSeed.eq(split)]
        require(set(d.videoId) == set(corpus.videoId), f"Corpus video set differs in split {split}")
        require(d.partition.value_counts().to_dict() == {"train":60,"validation":20,"test":20},
                f"Unexpected partition counts in split {split}")
        tests[split] = set(d.loc[d.partition.eq("test"), "videoId"])
    return tests


def read_metrics(path):
    m = pd.read_csv(path)
    m["model"] = m.model.map(canonical_model)
    require(not m.duplicated(KEY_COLUMNS).any(), "Duplicate run-level summary keys")
    expected = set(itertools.product(MODELS, SETTINGS, SPLITS, RUNS))
    require(set(m[KEY_COLUMNS].itertuples(index=False,name=None)) == expected,
            "Run-level summary must cover exactly 108 evaluations")
    require(m.macro_f1.notna().all() and m.macro_f1.between(0,1).all(),
            "Invalid reported macro-F1")
    return m.set_index(KEY_COLUMNS)


def metrics_from_counts(a):
    # Confusion count order: TN, FP, FN, TP. Preserve both class labels,
    # with zero contribution when a class has a zero F1 denominator.
    tn, fp, fn, tp = np.moveaxis(np.asarray(a, dtype=float), -1, 0)
    def ratio(num, den):
        return np.divide(num, den, out=np.zeros_like(den), where=den != 0)
    f0, f1 = ratio(2*tn, 2*tn+fp+fn), ratio(2*tp, 2*tp+fp+fn)
    return (f0+f1)/2



def validate_other_metrics(a, reported, name):
    tn, fp, fn, tp = a.sum(axis=0).astype(float)
    n = tn+fp+fn+tp
    def ratio(num, den):
        return num/den if den else 0.0
    p0,p1 = ratio(tn,tn+fn),ratio(tp,tp+fp)
    r0,r1 = ratio(tn,tn+fp),ratio(tp,tp+fn)
    f0,f1 = ratio(2*tn,2*tn+fp+fn),ratio(2*tp,2*tp+fp+fn)
    support0,support1 = tn+fp,tp+fn
    observed = {"macro_precision":(p0+p1)/2, "macro_recall":(r0+r1)/2,
                "weighted_precision":(p0*support0+p1*support1)/n,
                "weighted_recall":(r0*support0+r1*support1)/n,
                "weighted_f1":(f0*support0+f1*support1)/n,
                "accuracy":(tn+tp)/n}
    for col, value in observed.items():
        if col in reported:
            require(abs(value-float(reported[col]))<=0.00005001,
                    f"{name}: {col} differs from reported, {value} vs {reported[col]}")


def csv_sources(archives, extras, exclude):
    remaining = set(exclude)
    for archive in archives:
        with zipfile.ZipFile(archive) as z:
            for info in sorted(z.infolist(),key=lambda i:i.filename):
                if info.is_dir() or not info.filename.lower().endswith(".csv"):
                    continue
                if info.filename in remaining:
                    remaining.remove(info.filename)
                    continue
                # Never extract paths or publish text. Load relevant columns only.
                with z.open(info) as f:
                    yield f, f"{Path(archive).name}:{info.filename}"
    require(not remaining, f"Excluded archive members not found: {sorted(remaining)}")
    for path in extras:
        with open(path,"rb") as f:
            yield f, str(path)


def collect(args, corpus, tests, reported, videos):
    expected = set(reported.index)
    vc = {v:i for i,v in enumerate(videos)}
    membership = {s:corpus.index[corpus.videoId.isin(t)] for s,t in tests.items()}
    required = set(KEY_COLUMNS + ["slno","videoGroupId","y_true","y_pred"])
    wanted = required | {"contentType","bullyLabel","label_id","true_label","predicted_label",
                         "correct_prediction","macro_f1","test_samples"}
    counts, skipped, inconsistent = {}, [], []
    max_f1_error = 0.0
    for file, name in csv_sources(args.predictions_zip,args.extra_predictions,args.exclude_zip_member):
        d = pd.read_csv(file,usecols=lambda c:c in wanted)
        if not required.issubset(d.columns):
            if set(KEY_COLUMNS + ["macro_f1","test_samples"]).issubset(d.columns) and len(d)==1:
                key = (canonical_model(d.model.iloc[0]),d.setting.iloc[0],int(d.split_seed.iloc[0]),
                       int(d.run_seed.iloc[0]))
                require(key in expected, f"{name}: unexpected summary key")
                require(abs(float(d.macro_f1.iloc[0])-float(reported.loc[key,"macro_f1"])) < 0.00005001
                        and int(d.test_samples.iloc[0]) == int(reported.loc[key,"test_samples"]),
                        f"{name}: summary disagrees with run-level file")
                skipped.append({"input":name,"key":list(key)})
                continue
            raise ValueError(f"{name}: missing prediction columns {sorted(required-set(d.columns))}")
        model = canonical_model(one(d.model,"model",name))
        setting = one(d.setting,"setting",name)
        split = int(one(as_int(d.split_seed,name),"split_seed",name))
        run = int(one(as_int(d.run_seed,name),"run_seed",name))
        key = (model,setting,split,run)
        require(key in expected and key not in counts, f"{name}: duplicate or unexpected key {key}")
        for col in ["slno","videoGroupId","y_true","y_pred"]:
            d[col] = as_int(d[col],f"{name}:{col}")
        require(d.slno.is_unique and set(d.slno)==set(membership[split]),
                f"{name}: incomplete, duplicate or unexpected test instances")
        c = corpus.loc[d.slno]
        require(np.array_equal(d.videoGroupId.to_numpy(),c.grandparentSlno.to_numpy()),
                f"{name}: source-video group mismatch")
        require(np.array_equal(d.y_true.to_numpy(),c.label.to_numpy()),f"{name}: ground-truth mismatch")
        require(d.y_pred.isin([0,1]).all(),f"{name}: invalid predictions")
        for col, ref in [("contentType",c.contentType),("bullyLabel",c.bullyLabel),
                         ("label_id",d.y_true),("true_label",d.y_true.map({0:"not bully",1:"bully"})),
                         ("predicted_label",d.y_pred.map({0:"not bully",1:"bully"})),
                         ("correct_prediction",d.y_true.eq(d.y_pred))]:
            if col in d:
                require(np.array_equal(d[col].to_numpy(),ref.to_numpy()),
                        f"{name}: inconsistent {col}")
        k = np.array([vc[v] for v in c.videoId])
        a = np.zeros((len(videos),4),dtype=np.int64)
        np.add.at(a,(k,2*d.y_true.to_numpy()+d.y_pred.to_numpy()),1)
        require(int(a.sum()) == int(reported.loc[key,"test_samples"]),f"{name}: reported test size mismatch")
        error = abs(float(metrics_from_counts(a.sum(axis=0)))-float(reported.loc[key,"macro_f1"]))
        if error > 0.00005001:
            mismatch = {"input":name, "key":list(key),
                        "recomputed_macro_f1":float(metrics_from_counts(a.sum(axis=0))),
                        "reported_macro_f1":float(reported.loc[key,"macro_f1"])}
            if not args.allow_incomplete:
                raise ValueError(f"Run-level macro-F1 mismatch: {mismatch}")
            inconsistent.append(mismatch)
            continue
        validate_other_metrics(a,reported.loc[key],name)
        max_f1_error = max(error,max_f1_error)
        counts[key] = a
    missing = sorted(expected-set(counts))
    if missing and not args.allow_incomplete:
        raise ValueError(f"Missing prediction sets: {missing}. Summary-only entries: {skipped}")
    return counts, missing, skipped, inconsistent, max_f1_error



COUNT_COLUMNS = ["tn", "fp", "fn", "tp"]

def export_counts(counts, videos, tests, path):
    rows=[]
    for (model,setting,split,run), arr in sorted(counts.items()):
        for i,v in enumerate(videos):
            if v in tests[split]:
                rows.append([model,setting,split,run,v,*arr[i].tolist()])
    pd.DataFrame(rows,columns=KEY_COLUMNS+["videoId"]+COUNT_COLUMNS).to_csv(path,index=False)


def read_cluster_counts(path, splits_path, reported):
    table = pd.read_csv(path,dtype={"videoId":str})
    needed = KEY_COLUMNS + ["videoId"] + COUNT_COLUMNS
    require(set(table.columns)==set(needed),"Unexpected video-count columns")
    for col in ["split_seed","run_seed"]+COUNT_COLUMNS:
        table[col]=as_int(table[col],col)
    require((table[COUNT_COLUMNS]>=0).all().all(),"Negative counts")
    require(not table.duplicated(KEY_COLUMNS+["videoId"]).any(),"Duplicate video-count keys")
    require(len(table)==2160,"Expected 2,160 video-count rows")
    splits=pd.read_csv(splits_path,dtype={"videoId":str})
    require(set(splits.splitSeed)==set(SPLITS) and not splits.duplicated(["splitSeed","videoId"]).any(),
            "Invalid benchmark split keys")
    tests={s:set(splits.loc[(splits.splitSeed==s)&(splits.partition=="test"),"videoId"]) for s in SPLITS}
    require(all(len(t)==20 for t in tests.values()),"Each split must have 20 test videos")
    videos=sorted(set.union(*tests.values()))
    counts={}
    supports={}
    max_error=0.0
    for key,d in table.groupby(KEY_COLUMNS,sort=False):
        require(key in reported.index,"Unexpected video-count evaluation")
        require(set(d.videoId)==tests[key[2]],f"{key}: test video mismatch")
        a=d.set_index("videoId")[COUNT_COLUMNS].reindex(videos,fill_value=0).to_numpy(dtype=np.int64)
        require((d[COUNT_COLUMNS].sum(axis=1)>0).all(),f"{key}: empty video")
        require(int(a.sum())==int(reported.loc[key,"test_samples"]),f"{key}: sample count mismatch")
        error=abs(float(metrics_from_counts(a.sum(axis=0)))-float(reported.loc[key,"macro_f1"]))
        require(error<=0.00005001,f"{key}: inconsistent macro-F1")
        validate_other_metrics(a,reported.loc[key],str(key))
        max_error=max(max_error,error)
        for i,v in enumerate(videos):
            if v in tests[key[2]]:
                support=(int(a[i,0]+a[i,1]),int(a[i,2]+a[i,3]))
                require(v not in supports or supports[v]==support,f"{v}: unequal true class support")
                supports[v]=support
        counts[key]=a
    require(set(counts)==set(reported.index),"Incomplete comparison family")
    return counts,videos,tests,max_error


def holm(p):
    p = np.asarray(p,float)
    order = np.argsort(p)
    adj = np.empty(len(p))
    adj[order] = np.minimum(1,np.maximum.accumulate((len(p)-np.arange(len(p)))*p[order]))
    return adj


def run_inference(counts, videos, tests, args):
    # All settings/runs/splits use the same cluster multiplicity for a video.
    # This includes any video that appears in more than one split's test set.
    v = len(videos)
    rng_b, rng_p = [np.random.default_rng(s) for s in np.random.SeedSequence(args.seed).spawn(2)]
    w = rng_b.multinomial(v,np.full(v,1/v),size=args.bootstrap_reps).astype(float)
    present = np.array([[video in tests[s] for s in SPLITS] for video in videos],float)
    good = (w@present>0).all(axis=1)
    rejected = int((~good).sum())
    # A bootstrap draw without a test video for any split is undefined. Redraw
    # rather than assigning zero performance to the missing split.
    while not good.all():
        w[~good] = rng_b.multinomial(v,np.full(v,1/v),size=int((~good).sum()))
        good = (w@present>0).all(axis=1)
        rejected += int((~good).sum())
    # One Bernoulli swap for each source video, applied jointly to every
    # occurrence of that video in each setting, run and split, not per record.
    swaps = rng_p.integers(0,2,size=(args.permutation_reps,v),dtype=np.int8).astype(float)
    rows = []
    for model in MODELS:
        if any((model,t,s,r) not in counts for t in SETTINGS for s,r in KEYS):
            continue
        cf,fc = [np.stack([counts[(model,t,s,r)] for s,r in KEYS],axis=0).astype(float)
                 for t in SETTINGS]  # each: 9 x V x 4
        require(np.array_equal(cf[:,:,0]+cf[:,:,1],fc[:,:,0]+fc[:,:,1]) and
                np.array_equal(cf[:,:,2]+cf[:,:,3],fc[:,:,2]+fc[:,:,3]),f"{model}: unmatched class support")
        cf0,fc0 = cf.sum(axis=1),fc.sum(axis=1)
        fcf,ffc = metrics_from_counts(cf0),metrics_from_counts(fc0)
        d = ffc-fcf
        obs = float(d.mean())
        def weighted(mat, a):
            return (mat@a.transpose(1,0,2).reshape(v,36)).reshape(-1,9,4)
        bs = (metrics_from_counts(weighted(w,fc))-metrics_from_counts(weighted(w,cf))).mean(axis=1)
        # If a video's setting is swapped, transfer its entire confusion
        # counts to the opposite setting at every test occurrence.
        hits = 0
        for start in range(0,len(swaps),2000):
            transfer = weighted(swaps[start:start+2000],fc-cf)
            null = (metrics_from_counts(fc0-transfer)-metrics_from_counts(cf0+transfer)).mean(axis=1)
            hits += int(np.count_nonzero(np.abs(null)>=abs(obs)-1e-12))
        lo, hi = np.quantile(bs,[0.025,0.975])
        rows.append(dict(model=model,mean_context_free_macro_f1=float(fcf.mean()),
                         sd_context_free_macro_f1=float(fcf.std(ddof=1)),
                         mean_flat_context_macro_f1=float(ffc.mean()),
                         sd_flat_context_macro_f1=float(ffc.std(ddof=1)),
                         mean_delta_macro_f1=obs,sd_paired_run_delta=float(d.std(ddof=1)),
                         **{f"split_{s}_mean_delta":float(d[3*i:3*i+3].mean()) for i,s in enumerate(SPLITS)},
                         bootstrap_ci_lower=float(lo),bootstrap_ci_upper=float(hi),
                         permutation_exceedances=hits,raw_permutation_p=(hits+1)/(args.permutation_reps+1),
                         holm_adjusted_p=np.nan,holm_reject_0_05=None,
                         n_paired_evaluations=9,n_unique_test_videos=v,
                         bootstrap_reps=args.bootstrap_reps,permutation_reps=args.permutation_reps,
                         random_seed=args.seed))
    out = pd.DataFrame(rows)
    if len(out)==len(MODELS):
        out["holm_adjusted_p"] = holm(out.raw_permutation_p.to_numpy())
        out["holm_reject_0_05"] = out.holm_adjusted_p<=0.05
    return out,rejected


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--predictions-zip",nargs="+",help="One or more ZIP archives of test prediction CSVs")
    mode.add_argument("--cluster-counts",help="Reproduce results using public per-video confusion counts")
    p.add_argument("--extra-predictions",nargs="+",default=[],help="Additional standalone prediction CSVs")
    p.add_argument("--exclude-zip-member",action="append",default=[],help="Explicitly exclude a superseded ZIP member; repeat for multiple members")
    p.add_argument("--export-counts",help="Export video-level confusion counts after validating predictions")
    p.add_argument("--corpus",help="Original corpus .xlsx or .csv (required with prediction files)")
    p.add_argument("--splits",required=True,help="benchmark_splits.csv")
    p.add_argument("--run-results",required=True,help="bencodic_run_level_results.csv")
    p.add_argument("--output",default="bencodic_video_cluster_results.csv")
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--bootstrap-reps",type=int,default=10000)
    p.add_argument("--permutation-reps",type=int,default=100000)
    p.add_argument("--allow-incomplete",action="store_true",help="Diagnostic only: compute complete-model raw results, leave Holm correction blank")
    args = p.parse_args()
    require(args.bootstrap_reps>=10000 and args.permutation_reps>=10000,"Use at least 10,000 repetitions")
    m = read_metrics(args.run_results)
    if args.cluster_counts:
        require(not (args.extra_predictions or args.exclude_zip_member or args.export_counts or args.allow_incomplete),
                "Private-input options are not applicable to public-count mode")
        counts,videos,tests,err = read_cluster_counts(args.cluster_counts,args.splits,m)
        missing,skipped,inconsistent=[],[],[]
    else:
        require(args.corpus is not None,"--corpus is required with --predictions-zip")
        c = read_corpus(args.corpus)
        tests = read_splits(args.splits,c)
        videos = sorted(set.union(*tests.values()))
        counts,missing,skipped,inconsistent,err = collect(args,c,tests,m,videos)
        if args.export_counts:
            require(not missing,"Cannot export incomplete counts")
            export_counts(counts,videos,tests,args.export_counts)
    df,rejected = run_inference(counts,videos,tests,args)
    if missing:
        print("INCOMPLETE INPUT: six-model Holm correction not performed.",file=sys.stderr)
    df.to_csv(args.output,index=False,float_format="%.10f")
    print(json.dumps(dict(input_mode="public_video_counts" if args.cluster_counts else "private_predictions",
                          evaluation_sets_validated=len(counts),
                          prediction_decisions_represented=int(sum(a.sum() for a in counts.values())),
                          missing_or_inconsistent_prediction_sets=missing,summary_only_inputs=skipped,
                          inconsistent_inputs=inconsistent,
                          unique_test_videos=len(videos),test_video_multiplicity={
                              i:sum(sum(v in t for t in tests.values())==i for v in videos)
                              for i in (1,2,3)},
                          test_instances={s:int(m.reset_index().loc[lambda d:d.split_seed.eq(s),"test_samples"].iloc[0]) for s in SPLITS},
                          maximum_macro_f1_difference_from_reported=err,
                          rejected_empty_split_bootstrap_draws=rejected,
                          completed_models=df.model.tolist()),indent=2))
    print(df[["model","mean_delta_macro_f1","bootstrap_ci_lower","bootstrap_ci_upper",
              "raw_permutation_p","holm_adjusted_p"]].to_string(index=False))


if __name__ == "__main__":
    main()
