"""Reproducible outpatient doctor queue what-if experiment. Minutes, FCFS, no abandonment."""
import argparse
from pathlib import Path
import heapq
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

SCENARIOS = {'Baseline': (3, False), 'Add one doctor': (4, False), 'Redistribute appointments': (3, True), 'Combined': (4, True)}
N = 120
HORIZON = 480
REPS = 100
SEED = 2026

def inputs(seed):
    rng = np.random.default_rng(seed)
    # Same patients and consultation durations in every paired scenario.
    u = np.sort(rng.uniform(size=N))
    # 60% of appointments in first 2 hours; remainder over next 6 hours.
    peak = np.where(u < .6, u / .6 * 120, 120 + (u-.6)/.4*360)
    smooth = u * HORIZON
    service = rng.gamma(shape=4, scale=3, size=N) # mean 12 minutes
    return peak, smooth, service

def run_simpy(arrivals, services, doctors):
    import simpy
    env = simpy.Environment(); resource = simpy.Resource(env, capacity=doctors)
    records = []
    def patient(i, arrival, duration):
        yield env.timeout(float(arrival))
        with resource.request() as req:
            yield req
            start = env.now
            yield env.timeout(float(duration))
            records.append((i, arrival, start, env.now))
    for i, (a,s) in enumerate(zip(arrivals,services)):
        env.process(patient(i,a,s))
    env.run()
    return pd.DataFrame(records, columns=['patient','arrival','start','end']).sort_values('patient')

def run_reference(arrivals, services, doctors):
    # Independent exact FCFS event-scheduling implementation for validation/offline runs.
    free = [0.0]*doctors; heapq.heapify(free); records=[]
    for i in np.argsort(arrivals,kind='stable'):
        a=float(arrivals[i]); start=max(a,heapq.heappop(free)); end=start+float(services[i]); heapq.heappush(free,end)
        records.append((i,a,start,end))
    return pd.DataFrame(records,columns=['patient','arrival','start','end']).sort_values('patient')

def metrics(df, doctors):
    wait=df.start-df.arrival
    # Time integral of queue size over the scheduled day; arrivals after opening, no initial backlog.
    queue_minutes=np.maximum(0,np.minimum(df.start,HORIZON)-df.arrival).sum()
    busy=np.maximum(0,np.minimum(df.end,HORIZON)-df.start).sum()
    # Ties aggregated so simultaneous departure from queue and arrival do not inflate peak.
    events=pd.concat([pd.DataFrame({'time':df.arrival,'delta':1}),pd.DataFrame({'time':df.start,'delta':-1})])
    peak=events.groupby('time').delta.sum().sort_index().cumsum().max()
    return {'patients':len(df),'mean_wait_min':wait.mean(),'p90_wait_min':wait.quantile(.9),'wait_over_30_pct':100*(wait>30).mean(),'mean_visit_min':(df.end-df.arrival).mean(),'avg_queue_open':queue_minutes/HORIZON,'peak_queue':peak,'utilization_open_pct':100*busy/(doctors*HORIZON),'overtime_min':max(0,df.end.max()-HORIZON)}

def experiment(engine='simpy', reps=REPS, output='results'):
    run=run_simpy if engine=='simpy' else run_reference
    out=Path(output); out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for rep in range(reps):
        peak,smooth,service=inputs(SEED+rep)
        for name,(doctors,redistribute) in SCENARIOS.items():
            df=run(smooth if redistribute else peak,service,doctors)
            assert len(df)==N and (df.start>=df.arrival).all() and (df.end>=df.start).all()
            rows.append({'replication':rep,'scenario':name,'doctors':doctors,**metrics(df,doctors)})
    raw=pd.DataFrame(rows); raw.to_csv(out/'replications.csv',index=False)
    summary=raw.groupby(['scenario','doctors'],sort=False).mean(numeric_only=True).drop(columns='replication').reset_index()
    baseline=summary.mean_wait_min.iloc[0]; summary['wait_reduction_pct']=100*(baseline-summary.mean_wait_min)/baseline
    # Paired differences across replications; normal approximation Monte Carlo CI.
    pivot=raw.pivot(index='replication',columns='scenario',values='mean_wait_min')
    for i,r in summary.iterrows():
        d=pivot['Baseline']-pivot[r.scenario]; margin=1.96*d.std(ddof=1)/np.sqrt(reps)
        summary.loc[i,'wait_saved_min']=d.mean(); summary.loc[i,'saved_ci_low']=d.mean()-margin; summary.loc[i,'saved_ci_high']=d.mean()+margin
    summary['engine']=engine; summary['data_type']='synthetic assumptions'; summary.to_csv(out/'Scenario_Comparison.csv',index=False)
    for col,title in [('mean_wait_min','Mean waiting time (minutes)'),('avg_queue_open','Average queue during opening hours'),('utilization_open_pct','Doctor utilization during opening hours (%)'),('overtime_min','Overtime after closing (minutes)')]:
        fig,ax=plt.subplots(figsize=(8,4)); ax.bar(summary.scenario,summary[col]); ax.set_ylabel(title); ax.set_title(title+' — simulated'); ax.tick_params(axis='x',rotation=15); fig.tight_layout(); fig.savefig(out/(col+'.png'),dpi=150); plt.close(fig)
    print(summary.to_string(index=False)); return summary

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--engine',choices=['simpy','reference'],default='simpy'); parser.add_argument('--reps',type=int,default=REPS); parser.add_argument('--output',default='results'); args=parser.parse_args()
    if args.reps<2: parser.error('At least two replications required')
    experiment(args.engine,args.reps,args.output)
