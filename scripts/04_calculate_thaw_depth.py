from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]

def analyze_profile(profile):
    profile = profile.sort_values('depth')
    z,t = profile.depth.to_numpy(),profile.temperature.to_numpy()
    if len(z)<2: return np.nan,'too_few_points'
    if np.all(t<0): return 0.0,'all_frozen'
    if np.all(t>0): return np.nan,'all_thawed'
    crossings = list(z[t==0])
    for i in range(len(z)-1):
        if t[i]*t[i+1]<0:
            crossings.append(z[i]-t[i]*(z[i+1]-z[i])/(t[i+1]-t[i]))
    if not crossings: return np.nan,'no_crossing'
    return max(crossings),'interpolated'

def main():
    out = BASE/'data/depth/barrow'; out.mkdir(parents=True,exist_ok=True)
    figures = BASE/'figures'; figures.mkdir(exist_ok=True)
    df = pd.read_csv(BASE/'data/gtnp/pt_d_barrow.csv',low_memory=False)[['date','depth','temperature','flag']].copy()
    df['date'] = pd.to_datetime(df.date,errors='coerce')
    for col in ['depth','temperature']: df[col]=pd.to_numeric(df[col],errors='coerce')
    flags = ['no data entry','suspicious value - please check','duplicate entry - suggested to delete']
    df = df[~df.flag.fillna('').astype(str).str.strip().isin(flags)]
    df = df.dropna(subset=['date','depth','temperature']); df=df[df.depth>=0]
    df = df.groupby(['date','depth'],as_index=False).temperature.mean()
    rows=[]; plotted=False
    for dt,profile in df.groupby('date'):
        z,status=analyze_profile(profile); rows.append([dt,z,z*100,status])
        if not plotted and status=='interpolated' and z>0:
            fig,ax=plt.subplots(figsize=(5,5)); profile=profile.sort_values('depth')
            ax.plot(profile.temperature,profile.depth,'o-'); ax.axvline(0,linestyle='--',color='gray')
            ax.scatter([0],[z],color='tab:orange'); ax.invert_yaxis()
            ax.set(xlabel='Temperature (C)',ylabel='Depth (m)',title=f'Barrow: {dt:%Y-%m-%d}')
            fig.tight_layout(); fig.savefig(figures/'temperature_profile.png',dpi=300); plt.close(fig); plotted=True
    daily=pd.DataFrame(rows,columns=['date','thaw_depth_m','thaw_depth_cm','status'])
    daily.to_csv(out/'barrow_daily_thaw_depth.csv',index=False)
    fig,ax=plt.subplots(figsize=(12,4)); ax.plot(daily.date,daily.thaw_depth_cm)
    ax.set(xlabel='Date',ylabel='Thaw depth (cm)',title='Barrow: Daily thaw depth'); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(figures/'thaw_depth_timeseries.png',dpi=300); plt.close(fig)

if __name__ == '__main__': main()
