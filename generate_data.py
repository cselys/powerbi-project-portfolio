"""Deterministic synthetic project-portfolio data for a Power BI demo.
No client data. Fast path = data/clean; data/raw adds documented quality issues.
Run: python generate_data.py
"""
import csv, json, random
from datetime import date, timedelta
from pathlib import Path

ROOT=Path(__file__).resolve().parent; CLEAN=ROOT/'data/clean'; RAW=ROOT/'data/raw'
CLEAN.mkdir(parents=True,exist_ok=True); RAW.mkdir(parents=True,exist_ok=True)
rng=random.Random(20261214); AS_OF=date(2026,12,14)
DEPTS=['Product Development','Sourcing','Production','Quality','Logistics']
CATS=['Fashion','Lifestyle','Fitness','Corporate','PPE Workwear']
MILESTONES=['Sampling approved','Materials received','Production complete','Quality check','Shipment']
TASKS=['Tech pack','Sample review','Material booking','Capacity booking','Bulk production','Inline QC','Final QC','Shipping docs']

def write(folder,name,rows):
    with open(folder/f'{name}.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

people=[]
for i in range(1,25):
    people.append(dict(person_id=f'E{i:03d}',person_name=f'Person {i:02d}',department=DEPTS[(i-1)%5],capacity_hours_week=40 if i%6 else 32))
projects=[]; tasks=[]; milestones=[]; costs=[]; allocations=[]
for p in range(1,19):
    pid=f'P{p:03d}'; start=date(2026,6,1)+timedelta(days=(p-1)*9)
    planned_end=start+timedelta(days=150+rng.choice([0,15,30,45]))
    delay=rng.choice([-7,0,0,7,14,21,35]); forecast=planned_end+timedelta(days=delay)
    budget=rng.choice([60000,85000,120000,160000,220000,300000])
    # progress roughly follows elapsed time, with deliberate spread
    elapsed=min(1,max(.08,(AS_OF-start).days/max(1,(planned_end-start).days)))
    progress=min(.98,max(.05,elapsed+rng.choice([-.18,-.08,0,.05,.1])))
    if p in (2,5): progress=1.0; forecast=planned_end+timedelta(days=rng.choice([-3,6]))
    status='Complete' if progress==1 else ('At risk' if delay>=21 else 'In progress')
    projects.append(dict(project_id=pid,project_name=f'{CATS[(p-1)%5]} Program {p:02d}',department=DEPTS[(p-1)%5],manager=f'Manager {((p-1)%6)+1}',category=CATS[(p-1)%5],status=status,start_date=start,planned_end_date=planned_end,forecast_end_date=forecast,budget=budget))
    # tasks: first tasks complete, boundary task partial, rest not started
    done_float=progress*len(TASKS)
    for j,name in enumerate(TASKS):
        ps=start+timedelta(days=j*20); pe=ps+timedelta(days=24)
        if j+1<=done_float: pct=1.0; st='Complete'; actual=pe+timedelta(days=rng.choice([-4,0,3,9]))
        elif j<done_float: pct=round(done_float-j,2); st='In progress'; actual=''
        else: pct=0.0; st='Not started'; actual=''
        ph=rng.choice([40,60,80,120,160])
        tasks.append(dict(task_id=f'{pid}-T{j+1}',project_id=pid,person_id=f'E{((p+j*3-1)%24)+1:03d}',task_name=name,planned_start_date=ps,planned_end_date=pe,actual_end_date=actual,status=st,percent_complete=pct,planned_hours=ph,actual_hours=round(ph*pct*rng.choice([.9,1,1.12,1.25]),1)))
    for j,name in enumerate(MILESTONES):
        pd=start+timedelta(days=30+j*32); due=pd<=AS_OF
        complete=progress==1 or (due and rng.random()<.78)
        actual=pd+timedelta(days=rng.choice([-5,-2,0,4,10,18])) if complete else ''
        if isinstance(actual,date) and actual>AS_OF: actual=AS_OF
        milestones.append(dict(milestone_id=f'{pid}-M{j+1}',project_id=pid,milestone_name=name,planned_date=pd,actual_date=actual,status='Complete' if complete else ('Overdue' if due else 'Upcoming')))
    # monthly actuals through Dec 1; total tied to progress and cost efficiency
    total=budget*progress*rng.choice([.88,.96,1.05,1.16,1.28])
    months=[]; d=date(start.year,start.month,1)
    while d<=date(2026,12,1):
        months.append(d); d=date(d.year+(d.month==12),d.month%12+1,1)
    weights=[rng.uniform(.7,1.4) for _ in months]; s=sum(weights); spent=0
    for k,(d,w) in enumerate(zip(months,weights)):
        amt=round(total*w/s,2) if k<len(months)-1 else round(total-spent,2); spent+=amt
        costs.append(dict(date=d,project_id=pid,cost_category=['Materials','Labor','Logistics','Other'][k%4],actual_cost=amt))
    # allocations: 8 Mondays ending Dec 14, 3 people/project (some overload emerges)
    for wk in range(8):
        monday=date(2026,10,26)+timedelta(days=7*wk)
        if status=='Complete': continue
        for k in range(3):
            person=f'E{((p+k*7-1)%24)+1:03d}'
            allocations.append(dict(week_start_date=monday,project_id=pid,person_id=person,allocated_hours=rng.choice([8,12,16,20,24])))

dates=[]; d=date(2026,1,1)
while d<=date(2027,6,30):
    dates.append(dict(date=d,year=d.year,month_number=d.month,month_name=d.strftime('%b'),year_month=d.strftime('%Y-%m'),quarter=f'Q{(d.month-1)//3+1}')); d+=timedelta(days=1)
tables=dict(dim_project=projects,dim_person=people,dim_date=dates,fact_task=tasks,fact_milestone=milestones,fact_cost=costs,fact_allocation=allocations)
for n,r in tables.items(): write(CLEAN,n,r)
# Raw copies with small, documented defects
raw={n:[dict(x) for x in r] for n,r in tables.items()}
raw['dim_project'][3]['manager']=''; raw['dim_project'][7]['department']=' production '
raw['fact_task'][10]['project_id']=' p002 '; raw['fact_task'][25]['status']='in progress'
raw['fact_task'].append(dict(raw['fact_task'][0]))  # exact duplicate task
raw['fact_cost'][5]['actual_cost']=f"${raw['fact_cost'][5]['actual_cost']:,.2f}"
raw['fact_cost'].append(dict(raw['fact_cost'][1])) # duplicate cost row
raw['fact_milestone'][12]['planned_date']='12/01/2026' # mixed date format (same intended style issue)
for n,r in raw.items(): write(RAW,n,r)

# Expected values from CLEAN data, mirroring DAX definitions
budget=sum(x['budget'] for x in projects); actual=sum(float(x['actual_cost']) for x in costs)
completion=sum(x['planned_hours']*x['percent_complete'] for x in tasks)/sum(x['planned_hours'] for x in tasks)
due=[x for x in milestones if x['planned_date']<=AS_OF]
on_time=[x for x in due if x['actual_date'] and x['actual_date']<=x['planned_date']]
overdue=[x for x in tasks if x['planned_end_date']<AS_OF and x['status']!='Complete']
cap={x['person_id']:x['capacity_hours_week'] for x in people}
person_weeks={(x['person_id'],x['week_start_date']) for x in allocations}
util=sum(x['allocated_hours'] for x in allocations)/sum(cap[p] for p,w in person_weeks)
expected={
 'as_of':str(AS_OF),'projects':len(projects),'tasks':len(tasks),'milestones':len(milestones),
 'budget':round(budget,2),'actual_cost':round(actual,2),'budget_variance':round(budget-actual,2),
 'completion_pct':round(completion,6),'eac_simple':round(actual/completion,2),
 'forecast_overrun':round(actual/completion-budget,2),
 'avg_schedule_variance_days':round(sum((x['forecast_end_date']-x['planned_end_date']).days for x in projects)/len(projects),4),
 'milestones_due':len(due),'milestones_on_time':len(on_time),'milestone_achievement_pct':round(len(on_time)/len(due),6),
 'overdue_tasks':len(overdue),'utilization_pct':round(util,6),
 'allocated_hours':sum(x['allocated_hours'] for x in allocations),
 'capacity_hours_selected_person_weeks':sum(cap[p] for p,w in person_weeks)}
(ROOT/'expected_values.json').write_text(json.dumps(expected,indent=2)+'\n')
print(json.dumps(expected,indent=2))
