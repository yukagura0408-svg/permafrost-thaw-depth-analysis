import argparse
from pathlib import Path
import cdsapi

BASE = Path(__file__).resolve().parents[1] / 'data/ERA'
VARIABLES = {'t2m': '2m_temperature', 'rsn': 'snow_density', 'sd': 'snow_depth',
             **{f'swvl{i}': f'volumetric_soil_water_layer_{i}' for i in range(1, 5)}}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('year', type=int, choices=range(2005, 2016))
    parser.add_argument('variable', choices=VARIABLES)
    args = parser.parse_args()
    out = BASE / args.variable / str(args.year) / f'{args.variable}{args.year}.grib'
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.stat().st_size > 0:
        print('SKIP:', out)
        return
    temp = out.with_suffix('.grib.part')
    request = {'product_type': ['reanalysis'], 'variable': [VARIABLES[args.variable]],
               'year': [str(args.year)], 'month': [f'{m:02d}' for m in range(1,13)],
               'day': [f'{d:02d}' for d in range(1,32)],
               'time': [f'{h:02d}:00' for h in range(24)], 'data_format': 'grib',
               'download_format': 'unarchived', 'area': [72,190,51,230]}
    try:
        cdsapi.Client().retrieve('reanalysis-era5-single-levels', request).download(str(temp))
        if not temp.stat().st_size:
            raise ValueError('Empty download')
        temp.replace(out)
    finally:
        if temp.exists(): temp.unlink()
    print('Saved:', out)

if __name__ == '__main__': main()
