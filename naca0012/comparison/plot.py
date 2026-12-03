#!/usr/bin/env python3
"""Plot the archived rectangular slab, the disk study and the finite-wing sweep."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
TEAL = '#006e72'
BLUE = '#365d9e'
ORANGE = '#bd4e25'
GRAY = '#56606a'

def records(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))

def experiment():
    # Interpolate each trip configuration before averaging (shared angle support).
    series = []
    for line in (HERE / 'CLCD_Ladson_expdata.dat').read_text().splitlines():
        if line.lower().startswith('zone'):
            series.append([])
        elif line.strip() and line.strip()[0] in '-.0123456789':
            series[-1].append([float(value) for value in line.split()[:3]])
    data = [np.asarray(rows) for rows in series]
    last_common = min(rows[-1, 0] for rows in data)
    # Keep the measured incidences around stall to preserve the lift maximum.
    measured = np.concatenate([rows[:, 0] for rows in data])
    angles = np.unique(np.r_[0., 16., measured[(measured >= 0.) & (measured <= last_common)]])
    return angles, {k: np.mean([np.interp(angles, a[:,0], a[:,j]) for a in data], axis=0)
                    for j,k in [(1,'CL'),(2,'CD')]}

def section():
    angles, cl, cd = [], [], []
    for result in sorted((CASE/'variants').glob('a*_cut_tri/result.json')):
        v = json.loads(result.read_text())
        angles.append(int(v['variant'][1:3]))
        cl.append(v['results']['Cl'])
        cd.append(v['results']['Cd'])
    return angles, {'CL': cl, 'CD': cd}

def main():
    wing = records(CASE/'finite_wing/finite-wing-forces.csv')
    disk = records(CASE/'disk/results.csv')
    disk_markers = {'coarse': '^', 'medium': 'v', 'fine': 'D'}
    stable_disk = [r for r in disk if r['force_stable'].lower() == 'true']
    a_ref, ref = experiment()
    a_rect, rect = section()
    plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':10, 'axes.labelcolor':'#243848',
                         'xtick.color':'#384b58','ytick.color':'#384b58','savefig.facecolor':'white'})
    fig, axes = plt.subplots(1, 3, figsize=(14.0,5.35), gridspec_kw={'width_ratios':[1.13,1.13,0.89]})
    fig.subplots_adjust(left=.069,right=.984,top=.76,bottom=.22,wspace=.28)
    fig.text(.067,.91,'NACA 0012   |   Lift and drag versus incidence',weight='bold',fontsize=20,color='#15303f')
    fig.text(.069,.844,'Re = 6 million     ·     Steady SST     ·     Section measurements apply to the disk and rectangular slab',
             color='#445763',fontsize=11)
    for i,(ax,key,title) in enumerate(zip(axes,['CL','CD','CD'],['Lift coefficient','Drag coefficient','Section drag detail'])):
        detail = i == 2
        ax.set_axisbelow(True)
        ax.grid(axis='y',color='#e2e7e9',lw=.8)
        for side in ('top','right'): ax.spines[side].set_visible(False)
        for side in ('left','bottom'): ax.spines[side].set_color('#b6c0c5')
        ax.set_title(title,loc='left',fontsize=13,weight='bold',color='#15303f',pad=10)
        ax.set_xlabel('Angle of attack (°)')
        ax.set_ylabel(r'$C_L$' if key=='CL' else r'$C_D$')
        ax.set_xlim(-.8,16.9 if detail else 24.9)
        ax.set_xticks([0,4,8,12,16] if detail else [0,4,8,12,16,20,24])
        show_ref = (a_ref <= 16.) if detail else np.ones(len(a_ref), dtype=bool)
        ax.plot(a_ref[show_ref],ref[key][show_ref],color=GRAY,ls='--',lw=1.6,zorder=2)
        ax.plot(a_rect,rect[key],color=BLUE,marker='s',ms=4.7,lw=1.4,zorder=3)
        if not detail:
            steady=[r for r in wing if r['status']!='unsettled']
            ax.plot([float(r['angle_deg']) for r in steady],[float(r[key]) for r in steady],
                    color=TEAL,marker='o',ms=5,lw=1.65,zorder=3)
            for r in wing:
                if r['status']!='unsettled': continue
                y=float(r[key])
                ax.errorbar(float(r['angle_deg']),y,yerr=[[y-float(r[key+'_min'])],[float(r[key+'_max'])-y]],
                            fmt='o',ms=6,mfc='white',mec=TEAL,ecolor=TEAL,capsize=3,zorder=4)
        for r in stable_disk:
            ax.plot(float(r['angle_deg']),float(r[key]),ls='none',color=ORANGE,marker=disk_markers[r['level']],
                    ms=6,zorder=5)
    handles = [Line2D([],[],color=GRAY,ls='--',label='Ladson · tripped section'),
               Line2D([],[],color=BLUE,marker='s',label='Rectangular slab'),
               Line2D([],[],color=TEAL,marker='o',label='Sphere · finite wing')]
    for level, marker in disk_markers.items():
        if any(r['level'] == level for r in stable_disk):
            handles.append(Line2D([], [], color=ORANGE, marker=marker, ls='none', label='Disk · ' + level))
    fig.legend(handles=handles,loc='lower left',bbox_to_anchor=(.06,.045),frameon=False,ncol=len(handles),columnspacing=1.6)
    fig.text(.068,.018,'Open wing markers show unsettled steady runs. Bars span the last 50 iterations.',fontsize=9,color=GRAY)
    fig.savefig(HERE/'forces_vs_angle.png',dpi=180,metadata={'Software':'Matplotlib'})

if __name__ == '__main__':
    main()
