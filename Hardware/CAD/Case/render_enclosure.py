"""Render the saved engineering solids, without inventing product geometry."""
from pathlib import Path
import FreeCAD
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
ROOT=Path(__file__).resolve().parent/'prism_v003'
doc=FreeCAD.openDocument(str(ROOT/'prism_v003.FCStd'))
fig=plt.figure(figsize=(12,8),facecolor='#f4f6f8');ax=fig.add_subplot(111,projection='3d')
for obj in doc.Objects:
    n=obj.Name
    if n in ('fit_coupon','PCB_ENVELOPE'):continue
    color='#556b80';dz=0
    if n=='lid':color='#91a3b3';dz=70
    elif n.startswith('display_clamp'):color='#718899';dz=48
    elif n.startswith('DISPLAY'):color='#267daf';dz=55
    elif n.startswith('PCB_WITH'):color='#23866a';dz=28
    elif n.startswith('ENCODER'):color='#555b63';dz=28
    elif n.startswith('BATTERY'):color='#dd9850'
    elif n.startswith('SMA'):color='#b69a42'
    v,t=obj.Shape.tessellate(.4)
    polys=[[(v[i].x,v[i].y,v[i].z+dz) for i in tri] for tri in t]
    ax.add_collection3d(Poly3DCollection(polys,facecolor=color,edgecolor='none',alpha=1))
ax.set(xlim=(0,214),ylim=(-8,145),zlim=(0,125));ax.set_box_aspect((214,153,125));ax.view_init(elev=30,azim=-55);ax.set_axis_off()
fig.suptitle('PRISM portable enclosure — exploded engineering model',fontsize=16)
fig.text(.5,.06,'214 × 138 × 49.4 mm case • partial PCB models • physical fit and thermal testing pending',ha='center',fontsize=11)
fig.savefig(ROOT/'enclosure_exploded.png',dpi=160,bbox_inches='tight');plt.close(fig)
