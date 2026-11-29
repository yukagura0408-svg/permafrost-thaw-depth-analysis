import calendar
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parents[1] / 'data/ERA'
NX, NY = 161, 85
DTYPE = np.dtype('<f4')
UNDEF = -9.99e8

def main():
    for year in range(2005,2016):
        for month in range(1,13):
            ym = f'{year}{month:02d}'
            sd_file = BASE/'sd'/str(year)/f'sd{ym}.bin'
            rsn_file = BASE/'rsn'/str(year)/f'rsn{ym}.bin'
            out = BASE/'snowdepth'/str(year)/f'snowdepth{ym}.bin'
            count = calendar.monthrange(year,month)[1]*24*NX*NY
            if any(f.stat().st_size != count*4 for f in (sd_file,rsn_file)):
                raise ValueError(f'Invalid input size: {ym}')
            if out.exists() and out.stat().st_size == count*4: continue
            sd = np.fromfile(sd_file,dtype=DTYPE)
            rsn = np.fromfile(rsn_file,dtype=DTYPE)
            snowdepth = np.full(count,UNDEF,dtype=DTYPE)
            valid_sd = np.isfinite(sd) & (sd>=0) & (sd<100)
            valid_rsn = np.isfinite(rsn) & (rsn>0) & (rsn<1000)
            snowdepth[valid_sd & (sd==0)] = 0
            mask = valid_sd & valid_rsn & (sd>0)
            # Convert snow water equivalent to physical snow depth (m).
            snowdepth[mask] = sd[mask]*1000.0/rsn[mask]
            out.parent.mkdir(parents=True,exist_ok=True)
            temp = out.with_suffix('.bin.part')
            try:
                snowdepth.tofile(temp)
                if temp.stat().st_size != count*4: raise ValueError('Invalid output size')
                temp.replace(out)
            finally:
                if temp.exists(): temp.unlink()
            print('Saved:',out)

if __name__ == '__main__': main()
