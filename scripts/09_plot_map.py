import argparse
from pathlib import Path
import pygmt

p=argparse.ArgumentParser(); p.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]/'figures/study_area.png'); a=p.parse_args(); a.output.parent.mkdir(parents=True,exist_ok=True)
fig=pygmt.Figure()
fig.coast(region=[-170,-130,51,73],projection='M12c',land='gray85',water='white',shorelines='0.5p',frame='af')
fig.plot(x=-156.66152,y=71.30903,style='c0.25c',fill='red',pen='0.5p,black')
fig.text(x=-156.66152,y=71.30903,text='Barrow',offset='0.3c/-0.3c',font='11p,Helvetica-Bold')
fig.savefig(str(a.output),dpi=300)
