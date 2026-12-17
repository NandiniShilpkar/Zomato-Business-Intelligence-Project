from pathlib import Path
import nbformat

ROOT = Path.cwd()
NB = ROOT / "notebooks"
NB.mkdir(exist_ok=True)

def M(s): return nbformat.v4.new_markdown_cell(s.strip())
def C(s): return nbformat.v4.new_code_cell(s.strip())
def save(name, cells):
    n = nbformat.v4.new_notebook(cells=cells)
    n.metadata.kernelspec = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nbformat.write(n, NB / name)
    print("Created", NB / name)

setup = C("""
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib.pyplot as plt, seaborn as sns
ROOT=Path.cwd(); RAW=ROOT/'data'/'raw'; PROC=ROOT/'data'/'processed'
REPORTS=ROOT/'data'/'reports'
sns.set_theme()
pd.set_option('display.max_columns',100)
print('Project:',ROOT)
""")

save("01_Data_Quality_and_Cleaning.ipynb", [
M("""# 1. Data Quality and Cleaning Audit
Profile raw and processed CSVs without modifying source files. Review missing values, duplicates, types, and key candidates."""),
setup,
C("""
def profile(folder):
    out=[]
    for p in sorted(folder.glob('*.csv')):
        try:
            d=pd.read_csv(p,low_memory=False)
            out.append({'file':p.name,'rows':len(d),'columns':len(d.columns),
                        'duplicate_rows':int(d.duplicated().sum()),
                        'missing_cells':int(d.isna().sum().sum()),
                        'missing_pct':round(d.isna().mean().mean()*100,2)})
        except Exception as e: out.append({'file':p.name,'error':str(e)})
    return pd.DataFrame(out)
raw_profile=profile(RAW); processed_profile=profile(PROC)
display(raw_profile); display(processed_profile)
"""),
C("""
# Inspect raw table schemas and missingness.
for p in sorted(RAW.glob('*.csv')):
    d=pd.read_csv(p,nrows=1000,low_memory=False)
    print('\\\\n',p.name,d.shape)
    display(pd.DataFrame({'dtype':d.dtypes.astype(str),
                          'missing_pct':(d.isna().mean()*100).round(2),
                          'unique':d.nunique(dropna=True)}))
"""),
C("""
# Detailed check of a chosen table.
TABLE='orders.csv'
p=RAW/TABLE
if p.exists():
    d=pd.read_csv(p,low_memory=False)
    display(d.head())
    print('Exact duplicate rows:',d.duplicated().sum())
    display(d.isna().sum().sort_values(ascending=False).to_frame('missing'))
else: print('Not found; available:',[x.name for x in RAW.glob('*.csv')])
"""),
C("""
REPORTS.mkdir(parents=True,exist_ok=True)
raw_profile.to_csv(REPORTS/'notebook_raw_data_profile.csv',index=False)
processed_profile.to_csv(REPORTS/'notebook_processed_data_profile.csv',index=False)
print('Profiles saved to',REPORTS)
"""),
M("""## Review checklist
- Investigate duplicate primary keys before deleting records.
- Validate foreign keys against master tables.
- Document each missing-value treatment.
- Keep `data/raw/` unchanged; write cleaned outputs to `data/processed/`.""")
])

save("02_Exploratory_Data_Analysis.ipynb", [
M("""# 2. Exploratory Data Analysis
Explore the project's orders, customers, restaurants, and payments tables. Column discovery is based on the actual CSV files."""),
setup,
C("""
def load_table(name):
    for folder in [PROC,RAW]:
        p=folder/f'{name}.csv'
        if p.exists():
            print('Loaded',p); return pd.read_csv(p,low_memory=False)
    print(name,'not found'); return None
orders=load_table('orders'); customers=load_table('customers')
restaurants=load_table('restaurants'); payments=load_table('payments')
for name,d in [('orders',orders),('customers',customers),('restaurants',restaurants),('payments',payments)]:
    if d is not None: print(name,d.shape); display(d.head())
"""),
C("""
if orders is not None:
    nums=orders.select_dtypes(include=np.number)
    print('Numeric columns:',nums.columns.tolist())
    display(nums.describe().T)
    if len(nums.columns):
        nums.iloc[:,:6].hist(figsize=(14,8),bins=30)
        plt.tight_layout(); plt.show()
"""),
C("""
if orders is not None:
    nums=orders.select_dtypes(include=np.number)
    if nums.shape[1]>=2:
        plt.figure(figsize=(12,8))
        sns.heatmap(nums.corr(),cmap='coolwarm',center=0)
        plt.title('Orders numeric correlation'); plt.tight_layout(); plt.show()
"""),
C("""
if orders is not None:
    date_cols=[c for c in orders if any(k in c.lower() for k in ['date','time','created','timestamp'])]
    cats=[c for c in orders.select_dtypes(include='object') if orders[c].nunique(dropna=True)<=30]
    print('Potential date/time fields:',date_cols)
    print('Low-cardinality categories:',cats)
    for c in cats[:4]:
        display(orders[c].value_counts(dropna=False).head(15).to_frame('count'))
"""),
M("""## Business questions
1. Which cities/restaurants contribute the most orders?
2. How does demand vary by hour/day where timestamps are available?
3. Which payment methods are most common?
4. Are there outliers in order value or delivery duration?
5. Which findings support an operational decision?""")
])

save("03_SQL_Business_Analytics.ipynb", [
M("""# 3. SQL Business Analytics
Review SQL assets and optionally execute read-only business queries against PostgreSQL. Connection strings are never printed."""),
setup,
C("""
SQL_DIR=ROOT/'sql'
sql_files=sorted(SQL_DIR.glob('*.sql')) if SQL_DIR.exists() else []
print('SQL files:',len(sql_files))
for p in sql_files: print('-',p.name)
"""),
C("""
qfile=SQL_DIR/'business_queries.sql'
if qfile.exists():
    sql_text=qfile.read_text(encoding='utf-8',errors='replace')
    print(sql_text[:12000])
else: print('business_queries.sql not found')
"""),
C("""
import os
from sqlalchemy import create_engine,text
url=os.getenv('DATABASE_URL')
if not url:
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT/'.env'); url=os.getenv('DATABASE_URL')
    except ImportError: pass
engine=create_engine(url,pool_pre_ping=True) if url else None
if engine:
    with engine.connect() as con:
        print('Connected. Database:',con.execute(text('select current_database()')).scalar())
else: print('DATABASE_URL unavailable; live query execution skipped.')
"""),
C("""
# Basic semicolon-separated reader for the project's simple analytical SQL.
if engine and qfile.exists():
    statements=[s.strip() for s in sql_text.split(';') if s.strip()]
    audit=[]
    for i,s in enumerate(statements,1):
        clean=' '.join(line for line in s.splitlines() if not line.strip().startswith('--')).strip().lower()
        if not (clean.startswith('select') or clean.startswith('with')):
            print('Skipped non-SELECT statement',i); continue
        try:
            result=pd.read_sql_query(text(s),engine)
            print('Query',i,'->',result.shape); display(result.head(10))
            audit.append({'query':i,'status':'PASS','rows':len(result)})
        except Exception as e:
            print('Query',i,'error:',e); audit.append({'query':i,'status':'ERROR','error':str(e)})
    display(pd.DataFrame(audit))
"""),
M("""## SQL quality checklist
- State the business question each query answers.
- Confirm join keys and aggregation grain to avoid row multiplication.
- Document views and indexes.
- A failed query is not a successful result; investigate the error.""")
])

save("04_Delivery_Time_Prediction.ipynb", [
M("""# 4. Delivery Time Prediction — Evaluation
Inspect the order schema and existing delivery-model reports. Compare trained models with a simple baseline; do not overstate weak results."""),
setup,
C("""
orders=None
for folder in [PROC,RAW]:
    p=folder/'orders.csv'
    if p.exists(): orders=pd.read_csv(p,low_memory=False); print('Loaded',p); break
if orders is not None:
    print(orders.shape,orders.columns.tolist()); display(orders.head())
else: print('orders.csv not found')
"""),
C("""
if orders is not None:
    duration=[c for c in orders if any(k in c.lower() for k in ['delivery_time','delivery_minutes','duration','time_taken','actual_time'])]
    status=[c for c in orders if 'status' in c.lower()]
    print('Potential duration fields:',duration,'\\\\nStatus fields:',status)
    for c in duration: display(orders[c].describe())
"""),
C("""
# Find relevant existing evaluation outputs.
candidates=[]
for folder in [REPORTS,ROOT/'reports',ROOT/'models']:
    if folder.exists():
        candidates += [p for p in folder.rglob('*') if p.is_file() and
                       any(k in p.name.lower() for k in ['delivery','regression','benchmark','model_comparison'])]
for p in candidates: print(p.relative_to(ROOT))
"""),
C("""
for p in candidates:
    if p.suffix.lower()=='.csv':
        try:
            print('\\\\n',p.relative_to(ROOT)); display(pd.read_csv(p).head(25))
        except Exception as e: print('Could not read',p,e)
"""),
M("""## Audited project result and limitation
The previously reviewed benchmark had median-baseline MAE about **13.45 minutes**, compared with approximately **13.98–15.42 minutes** for tested regressors; R² was around zero or negative. Therefore, describe the delivery model as **experimental / not production-ready** unless a new, valid evaluation demonstrates improvement. This target concerns duration for orders eventually delivered, not cancellation prediction.""")
])

save("05_Customer_Churn_Analysis.ipynb", [
M("""# 5. Customer Churn Analysis — Temporal Evaluation
Analyze the corrected churn snapshot dataset. The label means no order during the next 60 days; it does not prove permanent customer loss."""),
setup,
C("""
p=PROC/'churn_snapshot_dataset_corrected.csv'
if p.exists():
    churn=pd.read_csv(p,low_memory=False); print(churn.shape); display(churn.head())
else:
    churn=None; print('Corrected dataset missing:',p)
"""),
C("""
if churn is not None:
    print(churn.columns.tolist())
    display(churn.dtypes.astype(str).to_frame('dtype'))
    display(churn.describe(include='all').T)
"""),
C("""
if churn is not None and 'churn_label' in churn:
    counts=churn.churn_label.value_counts(dropna=False).sort_index()
    display(counts.to_frame('records'))
    display((churn.churn_label.value_counts(normalize=True)*100).round(2).to_frame('percent'))
    counts.plot(kind='bar',title='Churn label distribution',xlabel='churn_label',ylabel='Snapshots')
    plt.tight_layout(); plt.show()
"""),
C("""
if churn is not None:
    date_col=next((c for c in churn if c.lower()=='snapshot_date'),None)
    cust_col=next((c for c in churn if c.lower() in ['customer_id','customerid']),None)
    if date_col:
        churn[date_col]=pd.to_datetime(churn[date_col],errors='coerce')
        print('Snapshot range:',churn[date_col].min(),'to',churn[date_col].max())
        if 'churn_label' in churn:
            monthly=churn.groupby(churn[date_col].dt.to_period('M')).churn_label.mean()
            monthly.plot(figsize=(12,4),marker='o',title='Monthly churn-label rate')
            plt.ylabel('Rate'); plt.tight_layout(); plt.show()
    if cust_col:
        print('Unique customers:',churn[cust_col].nunique())
        print('Customers with repeated snapshots:',int((churn[cust_col].value_counts()>1).sum()))
"""),
C("""
# Display available temporal churn reports.
files=[]
for folder in [REPORTS,ROOT/'reports',ROOT/'models']:
    if folder.exists():
        files += [x for x in folder.rglob('*') if x.is_file() and 'churn' in x.name.lower()
                  and x.suffix.lower() in ['.csv','.json','.txt']]
for x in sorted(set(files)):
    print('\\\\n---',x.relative_to(ROOT),'---')
    try:
        if x.suffix.lower()=='.csv': display(pd.read_csv(x).head(30))
        elif x.suffix.lower()=='.json':
            import json
            print(json.dumps(json.loads(x.read_text(encoding='utf-8')),indent=2)[:5000])
        else: print(x.read_text(encoding='utf-8',errors='replace')[:3000])
    except Exception as e: print('Could not read:',e)
"""),
M("""## Model interpretation warning
The audited temporal model had test ROC-AUC close to **0.49** and balanced accuracy **0.50**. It predicted every test observation as churn and matched the majority-class baseline. High accuracy/F1 therefore did not demonstrate useful class discrimination. Report it as an experimental baseline with insufficient predictive separation—not as a reliable churn predictor. The temporal split includes returning customers, so it is not an unseen-customer evaluation.""")
])

print("Notebook generation complete:")
for p in sorted(NB.glob("0*.ipynb")):
    print(p.name, f"{p.stat().st_size:,} bytes")
