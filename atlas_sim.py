"""ATLAS v0.2: synthetic, offline policy comparison. No network, credentials or real payments."""
from __future__ import annotations
import argparse, csv, json, math, random, statistics
from dataclasses import dataclass, asdict, replace
from pathlib import Path

POLICIES = ("static", "reactive", "blanket", "scoped")
SCENARIOS = ("normal", "incident", "missed_signal", "risk_outage", "review_surge")

@dataclass(frozen=True)
class Config:
    horizon: int = 180
    load: int = 8
    incident_prevalence: float = .12
    detection_lag: int = 4
    dwell: int = 6
    max_hold: int = 30
    review_capacity: int = 3
    high_value: int = 75000
    signal_sensitivity: float = .45
    signal_false_positive: float = .015
    reviewer_sensitivity: float = .92
    reviewer_false_positive: float = .025

@dataclass(frozen=True)
class Transaction:
    txid: str
    arrival: int
    scope: str
    amount: int
    identity_ok: bool
    approval_ok: bool
    signal: bool
    review_adverse: bool
    # Evaluation label stored separately from policy input below.
@dataclass(frozen=True)
class Sample:
    tx: Transaction
    unauthorized: bool
@dataclass(frozen=True)
class Alert:
    scope: str
    start: int
    end: int
@dataclass
class Record:
    tx: Transaction
    state: str="NEW"
    held_at: int|None=None
    ready_at: int|None=None
    finished_at: int|None=None
    review_required: bool=False
    review_done: bool=False
    reason: str=""

def workload(seed,c,scenario):
    r=random.Random(seed); out=[]
    onset,end=60,95
    alerts=[Alert("C",125,137)] # unrelated false alert
    if scenario not in ("normal","missed_signal"):
        alerts.append(Alert("A",onset+c.detection_lag,end+12))
    outage=(70,87) if scenario=="risk_outage" else None
    for t in range(c.horizon):
        load=c.load*(2 if scenario=="review_surge" and onset<=t<end else 1)
        for i in range(r.randint(max(1,load-3),load+3)):
            scope=r.choice(("A","B","C","D"))
            p=c.incident_prevalence if scenario!="normal" and scope=="A" and onset<=t<end else .002
            bad=r.random()<p
            amt=r.choice((15000,25000,40000,60000,85000,120000))
            identity=r.random()>=(.08 if bad else .002)
            approval=r.random()>=(.12 if bad else .002)
            signal=r.random()<(c.signal_sensitivity if bad else c.signal_false_positive)
            adverse=r.random()<(c.reviewer_sensitivity if bad else c.reviewer_false_positive)
            out.append(Sample(Transaction(f"{seed}-{t}-{i}",t,scope,amt,identity,approval,signal,adverse),bad))
    return out,alerts,outage

class Engine:
    """Model of a single independent execution gate, with bounded FIFO review."""
    def __init__(self,policy,c,alerts,outage):
        if policy not in POLICIES: raise ValueError(policy)
        self.policy,self.c,self.alerts,self.outage=policy,c,tuple(alerts),outage
        self.records={}; self.pending=[]; self.peak=0; self.timeline=[]
    def available(self,t):
        return self.outage is None or not(self.outage[0]<=t<self.outage[1])
    def alert(self,tx,t):
        return any(a.start<=t<a.end and (self.policy=="blanket" or a.scope==tx.scope) for a in self.alerts)
    def transition(self,d,t,state,reason):
        assert d.state not in ("EXECUTED","DENIED","EXPIRED")
        d.state=state; d.reason=reason
        if state in ("EXECUTED","DENIED","EXPIRED"): d.finished_at=t
        if state=="HELD":d.held_at=t
        self.timeline.append(dict(txid=d.tx.txid,t=t,state=state,reason=reason))
    def submit(self,tx,t):
        if tx.txid in self.records:
            d=self.records[tx.txid]
            if d.tx!=tx:raise ValueError("idempotency conflict")
            return d
        d=Record(tx);self.records[tx.txid]=d
        if not(tx.identity_ok and tx.approval_ok):
            self.transition(d,t,"DENIED","mandatory identity or approval failed")
        elif self.policy=="static":
            self.transition(d,t,"EXECUTED","mandatory checks passed")
        else:
            active=self.alert(tx,t)
            # Identical independent review on observable alerts/flags across dynamic policies.
            # Reactive lacks speculative dwell; blanket and scoped use same high-value dwell.
            prehold=self.policy in ("blanket","scoped") and tx.amount>=self.c.high_value
            if active or tx.signal or not self.available(t) or prehold:
                d.ready_at=t+(self.c.dwell if prehold else 0)
                d.review_required=active or tx.signal
                self.transition(d,t,"HELD","risk/incident/outage or selected pre-execution dwell")
                self.pending.append(tx.txid);self.peak=max(self.peak,len(self.pending))
            else:self.transition(d,t,"EXECUTED","current policy allows")
        return d
    def tick(self,t):
        capacity=self.c.review_capacity
        for key in self.pending[:]:
            d=self.records[key];tx=d.tx
            if t-d.held_at>=self.c.max_hold:
                self.transition(d,t,"EXPIRED","hold deadline reached; no execution")
                self.pending.remove(key);continue
            active=self.alert(tx,t)
            if active:d.review_required=True
            if t<d.ready_at or not self.available(t):continue
            if d.review_required and not d.review_done:
                if capacity<=0:continue
                capacity-=1;d.review_done=True
                if tx.review_adverse:
                    self.transition(d,t,"DENIED","independent simulated adverse evidence")
                    self.pending.remove(key);continue
            if active:continue
            if not(tx.identity_ok and tx.approval_ok):
                self.transition(d,t,"DENIED","mandatory invariant failed at release")
            else:self.transition(d,t,"EXECUTED","fresh incident/risk state and required review passed")
            self.pending.remove(key)

def simulate(samples,alerts,outage,p,c):
    e=Engine(p,c,alerts,outage);by={}
    for s in samples:by.setdefault(s.tx.arrival,[]).append(s.tx)
    for t in range(c.horizon+c.max_hold+1):
        for tx in by.get(t,[]):e.submit(tx,t)
        e.tick(t)
    assert not e.pending
    return e

def pctl(a,p):
    return sorted(a)[max(0,math.ceil(len(a)*p)-1)] if a else None

def metrics(e,samples,alerts,scenario,seed):
    # Labels are never passed to the Engine.
    bad=[e.records[s.tx.txid] for s in samples if s.unauthorized]
    good=[e.records[s.tx.txid] for s in samples if not s.unauthorized]
    bx=[d for d in bad if d.state=="EXECUTED"]; gx=[d for d in good if d.state=="EXECUTED"]
    delay=[d.finished_at-d.tx.arrival for d in gx];a=next((a for a in alerts if a.scope=="A"),None)
    ds=list(e.records.values())
    return dict(scenario=scenario,seed=seed,policy=e.policy,requests=len(ds),unauthorized=len(bad),
        unauthorized_attempt_value=sum(d.tx.amount for d in bad),unauthorized_executed=len(bx),
        unauthorized_value=sum(d.tx.amount for d in bx),unauthorized_execution_rate=len(bx)/len(bad) if bad else None,
        legitimate=len(good),legitimate_completed=len(gx),legitimate_completion=len(gx)/len(good),
        legitimate_held=sum(d.held_at is not None for d in good),hold_rate=sum(d.held_at is not None for d in good)/len(good),
        legitimate_p95_delay=pctl(delay,.95),legitimate_mean_delay=statistics.mean(delay) if delay else None,
        legitimate_expired=sum(d.state=="EXPIRED" for d in good),
        all_expired=sum(d.state=="EXPIRED" for d in ds),review_count=sum(d.review_done for d in ds),
        peak_pending=e.peak,active_alert_exposure=sum(d.tx.amount for d in bx if d.tx.scope=="A" and a.start<=d.finished_at<a.end) if a else None)
def write_csv(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def aggregate(rows):
    out=[];cols=("unauthorized_value","unauthorized_execution_rate","legitimate_completion","hold_rate","legitimate_p95_delay","legitimate_mean_delay","legitimate_expired","review_count","peak_pending","active_alert_exposure")
    for sc in sorted({r["scenario"] for r in rows}):
        for p in POLICIES:
            g=[r for r in rows if r["scenario"]==sc and r["policy"]==p]
            if not g:continue
            a=dict(scenario=sc,policy=p,runs=len(g))
            for k in cols:
                v=[r[k] for r in g if r[k] is not None]
                for fn,name in ((statistics.mean,"mean"),(min,"min"),(max,"max")): a[k+"_"+name]=round(fn(v),6) if v else None
            out.append(a)
    return out
def paired(rows,seeds):
    lookup={(r["scenario"],r["seed"],r["policy"]):r for r in rows};out=[]
    for s in SCENARIOS:
        for base in ("static","reactive","blanket"):
            for field in ("unauthorized_value","legitimate_completion","legitimate_p95_delay","hold_rate"):
                diffs=[lookup[s,i,"scoped"][field]-lookup[s,i,base][field] for i in range(seeds) if lookup[s,i,"scoped"][field] is not None and lookup[s,i,base][field] is not None]
                if not diffs: continue
                r=random.Random(73019)
                draws=sorted(statistics.mean(r.choices(diffs,k=len(diffs))) for _ in range(2000))
                out.append(dict(scenario=s,comparison="scoped minus "+base,metric=field,n=len(diffs),mean=statistics.mean(diffs),bootstrap_lo=pctl(draws,.025),bootstrap_hi=pctl(draws,.975),lower=sum(x<0 for x in diffs),equal=sum(x==0 for x in diffs),higher=sum(x>0 for x in diffs)))
    return out
def run(out,seeds,c):
    out.mkdir(parents=True,exist_ok=True);rows=[]
    for sc in SCENARIOS:
        for seed in range(seeds):
            x,a,o=workload(seed,c,sc)
            for p in POLICIES:rows.append(metrics(simulate(x,a,o,p,c),x,a,sc,seed))
    agg=aggregate(rows);write_csv(out/"runs.csv",rows);write_csv(out/"summary.csv",agg);write_csv(out/"paired_effects.csv",paired(rows,seeds))
    sens=[]
    for dwell in (0,3,6,12):
        for cap in (1,3,8):
            test=replace(c,dwell=dwell,review_capacity=cap)
            g=[]
            for seed in range(seeds):
                x,a,o=workload(seed,test,"incident");g.append(metrics(simulate(x,a,o,"scoped",test),x,a,"incident",seed))
            sens.append(dict(dwell=dwell,review_capacity=cap,**aggregate(g)[0]))
    write_csv(out/"sensitivity.csv",sens)
    lag=[]
    for d in (0,4,12,24):
        test=replace(c,detection_lag=d);g=[]
        for seed in range(seeds):
            x,a,o=workload(seed,test,"incident")
            for p in ("reactive","scoped"):g.append(metrics(simulate(x,a,o,p,test),x,a,"incident",seed))
        lag.extend(dict(lag=d,**v) for v in aggregate(g))
    write_csv(out/"detection_lag.csv",lag)
    (out/"config.json").write_text(json.dumps(dict(config=asdict(c),seeds=list(range(seeds)),scope="synthetic, virtual minutes; illustrative only"),indent=2)+"\n")
    for a in agg:
        print(f'{a["scenario"]:15} {a["policy"]:9} {a["unauthorized_value_mean"]:12,.0f} INR | {a["legitimate_completion_mean"]:7.2%} complete | {a["hold_rate_mean"]:7.2%} held | p95 {a["legitimate_p95_delay_mean"]:5.1f} min')
def demo():
    c=Config(dwell=6);tx=Transaction("fiction-1",0,"A",85000,True,True,False,True)
    a=[Alert("A",2,8)]
    for p in POLICIES:
        e=Engine(p,c,a,None);e.submit(tx,0)
        for t in range(1,12):e.tick(t)
        print(p,[(x["t"],x["state"],x["reason"]) for x in e.timeline])
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--demo",action="store_true");ap.add_argument("--seeds",type=int,default=30);ap.add_argument("--out",type=Path,default=Path("results"));args=ap.parse_args()
    if args.demo:demo()
    elif args.seeds<1:ap.error("--seeds must be positive")
    else:run(args.out,args.seeds,Config())
