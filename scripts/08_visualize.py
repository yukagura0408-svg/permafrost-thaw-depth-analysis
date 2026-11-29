import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(); p.add_argument('--results',type=Path,default=BASE/'results'); p.add_argument('--output',type=Path,default=BASE/'figures'); a=p.parse_args(); a.output.mkdir(parents=True,exist_ok=True)
    def save(fig,name):
        fig.tight_layout(); fig.savefig(a.output/name,dpi=300); plt.close(fig)
    df=pd.read_csv(a.results/'predictions.csv',parse_dates=['date']); m=pd.read_csv(a.results/'metrics.csv').iloc[0]
    fig,ax=plt.subplots(figsize=(12,4)); ax.plot(df.date,df.thaw_depth_cm,label='Observed',color='black'); ax.plot(df.date,df.rf_pred,label='Random Forest',color='tab:blue'); ax.set(xlabel='Date',ylabel='Thaw depth (cm)',title='Barrow: Test period'); ax.legend(); ax.grid(alpha=.25); save(fig,'prediction_timeseries.png')
    fig,ax=plt.subplots(figsize=(5.5,5.5)); ax.scatter(df.thaw_depth_cm,df.rf_pred,s=12,alpha=.5); lim=max(10,np.ceil(max(df.thaw_depth_cm.max(),df.rf_pred.max())/10)*10); ax.plot([0,lim],[0,lim],'k--',linewidth=1); ax.set(xlim=(0,lim),ylim=(0,lim),xlabel='Observed thaw depth (cm)',ylabel='Predicted thaw depth (cm)'); ax.set_aspect('equal',adjustable='box'); ax.text(.05,.95,f"N = {m.N}\nR² = {m.R2:.3f}\nRMSE = {m.RMSE:.2f} cm\nBias = {m.Bias:.2f} cm",transform=ax.transAxes,va='top'); save(fig,'prediction_scatter.png')
    imp=pd.read_csv(a.results/'feature_importance.csv').sort_values('importance'); fig,ax=plt.subplots(figsize=(7,4)); ax.barh(imp.feature,imp.importance); ax.set(xlabel='Impurity-based importance',title='Random Forest'); save(fig,'feature_importance.png')
    corr=pd.read_csv(a.results/'correlation.csv',index_col=0); fig,ax=plt.subplots(figsize=(8,7)); im=ax.imshow(corr,cmap='RdBu_r',vmin=-1,vmax=1); ax.set_xticks(range(len(corr))); ax.set_yticks(range(len(corr))); ax.set_xticklabels(corr.columns,rotation=45,ha='right'); ax.set_yticklabels(corr.index); fig.colorbar(im,ax=ax)
    for i in range(len(corr)):
        for j in range(len(corr)):
            v=corr.iloc[i,j]; ax.text(j,i,f'{v:.2f}',ha='center',va='center',color='white' if abs(v)>.6 else 'black')
    ax.set_title('Pearson correlation: Training period'); save(fig,'correlation_matrix.png')
if __name__=='__main__': main()
