import calendar
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / 'data/ERA'
VARIABLES = ['t2m','rsn','sd','swvl1','swvl2','swvl3','swvl4']
NX, NY = 161, 85

def main():
    if sys.byteorder != 'little': raise RuntimeError('Little-endian system required')
    for var in VARIABLES:
        for year in range(2005,2016):
            source = BASE / var / str(year) / f'{var}{year}.grib'
            inventory = subprocess.run(['wgrib','-s','-verf',str(source)], check=True, capture_output=True, text=True).stdout
            records = []
            for line in inventory.splitlines():
                match = re.search(r':d=(\d{8}):',line)
                if not match: raise ValueError('Invalid inventory: '+line)
                records.append((datetime.strptime('20'+match.group(1),'%Y%m%d%H'),line))
            records.sort()
            hours = (366 if calendar.isleap(year) else 365)*24
            if len(records)!=hours or any(dt!=datetime(year,1,1)+timedelta(hours=i) for i,(dt,_) in enumerate(records)):
                raise ValueError(f'Missing or duplicate records: {source}')
            for month in range(1,13):
                out = source.parent / f'{var}{year}{month:02d}.bin'
                size = calendar.monthrange(year,month)[1]*24*NX*NY*4
                if out.exists() and out.stat().st_size==size: continue
                temp = out.with_suffix('.bin.part')
                lines = '\n'.join(line for dt,line in records if dt.month==month)+'\n'
                try:
                    subprocess.run(['wgrib',str(source),'-i','-nh','-bin','-o',str(temp)],input=lines,text=True,check=True,capture_output=True)
                    if temp.stat().st_size!=size: raise ValueError(f'Invalid BIN size: {out}')
                    temp.replace(out)
                finally:
                    if temp.exists(): temp.unlink()
                print('Saved:',out)

if __name__ == '__main__': main()
