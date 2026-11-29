from pathlib import Path
import numpy as np
import pandas as pd

BASE=Path(__file__).resolve().parents[1]
FEATURES=['t2m','snowdepth','swvl1','swvl2','swvl3','swvl4']
TARGET='thaw_depth_cm'

def main():
    out=BASE/'data/rf/barrow'
    depth=pd.read_csv(BASE/'data/depth/barrow/barrow_daily_thaw_depth.csv',parse_dates=['date'])[['date',TARGET,'status']]
    era=pd.read_csv(out/'barrow_era_daily.csv',parse_dates=['date'])[['date']+FEATURES]
    df=depth.merge(era,on='date',how='left',validate='one_to_one').sort_values('date')
    for col in FEATURES+[TARGET]: df[col]=pd.to_numeric(df[col],errors='coerce')
    df=df.replace([np.inf,-np.inf],np.nan)
    print('Missing values:'); print(df.isna().sum())
    clean=df[df[TARGET]>=0].dropna(subset=FEATURES+[TARGET])
    if clean.empty: raise ValueError('No valid observations')
    clean.to_csv(out/'barrow_rf_dataset.csv',index=False)
    print('Valid records:',len(clean)); print(clean[FEATURES+[TARGET]].describe())

if __name__ == '__main__': main()
