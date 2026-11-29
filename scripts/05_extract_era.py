import calendar
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
FEATURES = ['t2m','snowdepth','swvl1','swvl2','swvl3','swvl4']
NX, NY = 161,85

def main():
    lon=190+np.arange(NX)*.25; lat=72-np.arange(NY)*.25
    ix=np.argmin(abs(lon-(-156.66152%360))); iy=np.argmin(abs(lat-71.30903))
    print('Selected grid:',lat[iy],lon[ix])
    months=[]
    for year in range(2005,2016):
        for month in range(1,13):
            nt=calendar.monthrange(year,month)[1]*24
            df=pd.DataFrame({'date':pd.date_range(f'{year}-{month:02d}-01',periods=nt,freq='h')})
            for var in FEATURES:
                path=BASE/'data/ERA'/var/str(year)/f'{var}{year}{month:02d}.bin'
                if path.stat().st_size!=nt*NY*NX*4: raise ValueError(f'Invalid size: {path}')
                data=np.memmap(path,dtype='<f4',mode='r',shape=(nt,NY,NX))
                values=np.array(data[:,iy,ix],dtype=float); del data
                values[~np.isfinite(values)|(abs(values)>1e8)]=np.nan
                df[var]=values-273.15 if var=='t2m' else values
            months.append(df)
    hourly=pd.concat(months,ignore_index=True).set_index('date')
    daily=hourly.resample('D').mean().where(hourly.resample('D').count()==24)
    out=BASE/'data/rf/barrow'; out.mkdir(parents=True,exist_ok=True)
    hourly.to_csv(out/'barrow_era_hourly.csv'); daily.to_csv(out/'barrow_era_daily.csv')
    print(daily.describe()); print(daily.isna().sum())

if __name__ == '__main__': main()
