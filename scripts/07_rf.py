import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import ParameterGrid
from sklearn.metrics import r2_score, mean_squared_error

BASE = Path(__file__).resolve().parents[1] / 'data/rf/barrow'
FEATURES = ['t2m', 'snowdepth', 'swvl1', 'swvl2', 'swvl3', 'swvl4']
TARGET = 'thaw_depth_cm'
SETS = {'Exp1': FEATURES, 'Exp2': FEATURES + ['TDD'], 'Exp3': FEATURES + ['TDD', 'FDD']}
GRID = {'n_estimators': [100, 300], 'max_depth': [5, 10, None],
        'min_samples_leaf': [1, 5, 10], 'max_features': [1.0, 'sqrt']}

def metrics(y, p):
    return {'N': len(y), 'R2': r2_score(y, p) if len(y)>1 and np.var(y)>0 else np.nan,
            'RMSE': np.sqrt(mean_squared_error(y,p)), 'Bias': np.mean(p-y)}

def model(params):
    return RandomForestRegressor(**params, random_state=42, n_jobs=2)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', type=Path, default=BASE)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1]/'results')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    # Calculate cumulative degree days from complete ERA5 records.
    era = pd.read_csv(args.data_dir/'barrow_era_daily.csv', parse_dates=['date']).set_index('date').sort_index().asfreq('D')
    if era['t2m'].isna().any() or (era.index[0].month, era.index[0].day)!=(1,1):
        raise ValueError('Complete daily temperature starting January 1 is required')
    era['TDD'] = era['t2m'].clip(lower=0).groupby(era.index.year).cumsum()
    era['FDD'] = (-era['t2m']).clip(lower=0).groupby(era.index.year).cumsum()
    df = pd.read_csv(args.data_dir/'barrow_rf_dataset.csv', parse_dates=['date'])
    df = df.merge(era[['TDD','FDD']], left_on='date', right_index=True, validate='one_to_one', how='left')
    df = df.replace([np.inf,-np.inf],np.nan).dropna(subset=SETS['Exp3']+[TARGET]).sort_values('date')
    df = df[df[TARGET]>=0].copy()
    train = df[df.date<'2011-01-01']; val = df[(df.date>='2011-01-01') & (df.date<'2012-01-01')]; test = df[df.date>='2012-01-01']
    if min(len(train),len(val),len(test))==0: raise ValueError('Empty temporal split')
    print('Train:',len(train),'Validation:',len(val),'Test:',len(test))
    train[SETS['Exp3']+[TARGET]].describe().to_csv(args.output/'basic_statistics.csv')
    # Compare feature sets using validation data only.
    searches=[]; experiments=[]; best_settings={}
    for name, features in SETS.items():
        best=None
        for params in ParameterGrid(GRID):
            rf=model(params); rf.fit(train[features],train[TARGET])
            score=metrics(val[TARGET].to_numpy(),rf.predict(val[features]))
            searches.append({'experiment':name,**params,**score})
            if best is None or score['RMSE']<best[0]['RMSE']: best=(score,params.copy())
        score,params=best; best_settings[name]=params
        experiments.append({'experiment':name,'features':','.join(features),**params,**score})
        print(name,score,params)
    pd.DataFrame(searches).to_csv(args.output/'parameter_search.csv',index=False)
    table=pd.DataFrame(experiments); table.to_csv(args.output/'feature_experiments.csv',index=False)
    winner=min(experiments,key=lambda x:x['RMSE'])['experiment']; features=SETS[winner]
    final=pd.concat([train,val]); rf=model(best_settings[winner]); rf.fit(final[features],final[TARGET])
    pred=rf.predict(test[features]); result={'experiment':winner,**metrics(test[TARGET].to_numpy(),pred)}
    pd.DataFrame([result]).to_csv(args.output/'metrics.csv',index=False)
    test[['date',TARGET]].assign(rf_pred=pred).to_csv(args.output/'predictions.csv',index=False)
    pd.DataFrame({'feature':features,'importance':rf.feature_importances_}).sort_values('importance',ascending=False).to_csv(args.output/'feature_importance.csv',index=False)
    train[features+[TARGET]].corr().to_csv(args.output/'correlation.csv')
    print('Final test:',result)

if __name__=='__main__': main()
