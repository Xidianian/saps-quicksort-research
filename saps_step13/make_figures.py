from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from scipy.optimize import brentq
P=Path(__file__).resolve().parent
D=P/'source_data'; O=P/'figures'; O.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,'axes.titlesize':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','figure.dpi':150,'savefig.dpi':600,'axes.axisbelow':True,'axes.grid':False})
BLUE='#0072B2'; ORANGE='#D55E00'; GREEN='#009E73'; GRAY='#68747D'; LIGHT='#E9EFF3'; BLACK='#202D38'
NAMES={'saps_v1_corrected':'SAPS v1','saps_v2_p23':'SAPS v2','saps_v3_active':'SAPS v3','saps_v4':'SAPS v4','bm_split_end':'BM'}
FAM={'random':'Random','sorted':'Sorted','reversed':'Reverse sorted','nearly_sorted':'Nearly sorted','organ_pipe':'Organ pipe','sawtooth':'Sawtooth','sqrt_dup':'Duplicate-rich','all_equal':'All equal','alternating':'Alternating','zipf':'Zipf-like','runs':'Sorted runs','mixed':'Mixed structure'}
V={'bm':'BM','full':'Frozen v4','no_feedback':'No feedback','no_equal_fraction':'No equal fraction','no_partition_cmp':'No comparison ratio','no_risk':'No risk penalty','threshold64':'Threshold 64','threshold512':'Threshold 512','threshold2048':'Threshold 2,048','pivot_only':'Pivot only','partition_only':'Partition only'}
def load(n):return pd.read_csv(D/(n+'.csv'))
s=load('core_statistics'); m=load('core_movement'); f=load('core_family'); ab=load('ablation_summary'); b=load('block_statistics'); st=load('stress_summary'); tail=load('tail_pairs'); mv=load('movement_sensitivity'); runs=load('core_runs')
assert len(runs)==930 and runs.root.nunique()==186 and (runs.status=='ok').all() and len(load('ablation_runs'))==726 and len(load('stress_runs'))==140
assert (runs.groupby('root').algorithm.nunique()==5).all()
assert np.allclose(s.family_weighted_savings,b['mean'])
assert len(tail)==252
captions={}
def save(fig,num,slug,caption):
    stem=O/f'Fig{num:02d}_{slug}'
    for ext in ('pdf','svg','png'):fig.savefig(stem.with_suffix('.'+ext),bbox_inches='tight',pad_inches=.09,facecolor='white')
    plt.close(fig); captions[f'Figure {num}']=caption

def panel(ax,t):ax.set_title(t,loc='left',fontweight='bold',pad=8)
def zero(ax):ax.axvline(0,color=GRAY,lw=.9,ls='--',zorder=0);ax.grid(axis='x',alpha=.15)
def box(ax,x,y,w,h,text,fc=LIGHT,ec=GRAY,fs=9):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0.009,rounding_size=0.012',facecolor=fc,edgecolor=ec,lw=.9));ax.text(x,y,text,ha='center',va='center',fontsize=fs,color=BLACK)
def arrow(ax,a,b,label=None):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=10,lw=.9,color=GRAY,shrinkA=2,shrinkB=2));
    if label:ax.text((a[0]+b[0])/2,(a[1]+b[1])/2,label,ha='center',va='center',fontsize=8,bbox=dict(fc='white',ec='none',pad=1))
# 1: research framework
fig,ax=plt.subplots(figsize=(7.1,5.25));ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
box(ax,.5,.93,.80,.085,'Research question: when does adaptive Quicksort pay off?', '#DCEEF8',BLUE,10)
for x,t in zip([.18,.5,.82],['Structural pilots\nAcquisition cost','Pivot-sample reuse\nLow-cost signals','Parent feedback\nDecision information']):box(ax,x,.76,.28,.095,t);arrow(ax,(.5,.885),(x,.815));arrow(ax,(x,.705),(.5,.645))
box(ax,.5,.59,.78,.10,'Counterfactual action costs\nPartition + fixed continuation; grouped recursive states', '#E5F2ED',GREEN)
arrow(ax,(.5,.53),(.5,.475));box(ax,.5,.42,.78,.09,'Freeze SAPS v1–v4 and guarded Bentley–McIlroy\nNo further performance tuning')
for x,t in zip([.18,.5,.82],['Primary benchmark\n186 inputs · 930 runs','Explanatory ablation\n66 inputs · 726 runs','Static stress tests\n70 inputs · 140 runs']):arrow(ax,(.5,.365),(x,.30));box(ax,x,.245,.28,.105,t);arrow(ax,(x,.185),(.5,.12))
box(ax,.5,.065,.89,.10,'Comparison savings · practical equivalence · data movement · tail risk\nConditional evidence; optimized runtime untested','#DCEEF8',BLUE)
save(fig,1,'research_framework','Integrated research design. Development experiments precede the freeze; primary, explanatory and static stress-test datasets remain separate. Counts denote sorting executions, not independent statistical units.')
# 2 exact tree + guard
policy=json.loads((D/'policies.json').read_text())['10_1.0_128']; t,threshold=policy
assert threshold==128 and t['feature']==5 and t['right']['left']['feature']==7
fig,(ax,ax2)=plt.subplots(1,2,figsize=(7.15,4.7),gridspec_kw={'width_ratios':[1,1.1]});fig.subplots_adjust(wspace=.09)
for a in (ax,ax2):a.set(xlim=(0,1),ylim=(0,1));a.axis('off')
panel(ax,'(a) Guarded execution');panel(ax2,'(b) Frozen policy tree')
for y,txt,fc in [( .91,'Current subarray',LIGHT),(.74,'m ≤ 24: insertion sort and return\nElse if d ≥ B: heapsort and return', '#E5F2ED'),(.56,'Root or m < 128: A0\nOtherwise: learned policy',LIGHT),(.38,'Execute selected partition\nRead existing operation counts',LIGHT),(.20,'Update child feedback\nRecurse on smaller child;\niterate on larger child', '#E5F2ED')]:box(ax,.5,y,.92,.115,txt,fc,fs=8.3)
for y in [.91,.74,.56,.38]:arrow(ax,(.5,y-.06),(.5,y-.11))
ax.text(.5,.055,r'$B=2\lfloor\log_2 n\rfloor+2$',ha='center',fontsize=9)
box(ax2,.5,.9,.88,.105,f'e ≤ {t["threshold"]:.6f}', '#DCEEF8',BLUE,9)
box(ax2,.18,.68,.27,.12,'A0\nBM',LIGHT,GRAY,9);box(ax2,.69,.68,.54,.115,f'e ≤ {t["right"]["threshold"]:.6f}', '#DCEEF8',BLUE,9)
arrow(ax2,(.38,.84),(.18,.75),'Yes');arrow(ax2,(.63,.84),(.69,.75),'No')
box(ax2,.40,.44,.50,.115,f'c ≤ {t["right"]["left"]["threshold"]:.6f}', '#DCEEF8',BLUE,9);box(ax2,.83,.44,.27,.12,'A4\nMed-3 DNF','#E5F2ED',GREEN,8)
arrow(ax2,(.61,.62),(.40,.51),'Yes');arrow(ax2,(.79,.62),(.83,.51),'No')
box(ax2,.24,.21,.39,.12,'A1\nNinther DNF','#E5F2ED',GREEN,8);box(ax2,.72,.21,.39,.12,'A4\nMed-3 DNF','#E5F2ED',GREEN,8)
arrow(ax2,(.34,.38),(.24,.28),'Yes');arrow(ax2,(.54,.38),(.72,.28),'No')
ax2.text(.5,.055,'e: finalized equal-key fraction\nc: partition comparisons per element',ha='center',fontsize=8)
save(fig,2,'frozen_policy','Guarded SAPS v4 execution and actual exported decision tree (thresholds rounded for display only). Root and subarrays below 128 elements use A0; insertion and introspective guards take precedence. BM denotes the controlled guarded Bentley–McIlroy adaptation.')
# 3 performance
fig,(ax,ax2)=plt.subplots(1,2,figsize=(7.15,4.6),gridspec_kw={'width_ratios':[1,1.12]});fig.subplots_adjust(wspace=.53)
mm=m.set_index('algorithm').loc[list(NAMES)]
ax.barh(range(5),mm.comparisons/1000,color=[GRAY,GRAY,GRAY,BLUE,'#B8C1C8']);ax.set_yticks(range(5),[NAMES[k] for k in mm.index]);ax.invert_yaxis();ax.set_xlabel('Mean comparisons (thousands)');panel(ax,'(a) All 186 matched inputs');ax.grid(axis='x',alpha=.17)
for i,v in enumerate(mm.comparisons/1000):ax.text(v+2,i,f'{v:.3f}',va='center',fontsize=8)
ax.set_xlim(0,170)
fv=f[f.algorithm=='saps_v4'].set_index('kind').loc[list(FAM)]
y=np.arange(len(fv));ax2.barh(y,fv.mean_savings,color=np.where(fv.mean_savings>=0,BLUE,ORANGE));ax2.set_yticks(y,[FAM[k] for k in fv.index],fontsize=8);ax2.invert_yaxis();zero(ax2);ax2.set_xlabel('Mean comparison savings (%)');panel(ax2,'(b) SAPS v4 by family');ax2.set_xlim(-.75,.8)
save(fig,3,'comparative_performance','Primary benchmark: 186 matched arrays of 10,000 elements. Panel (a) reports arithmetic mean comparisons per input; panel (b) reports within-family mean paired percentage savings against BM. Six deterministic families contribute one input each; six stochastic families contribute 30 each.')
# 4 intervals and equivalence
fig,(ax,ax2)=plt.subplots(2,1,figsize=(7.1,4.8),gridspec_kw={'height_ratios':[1.4,1]});fig.subplots_adjust(hspace=.75,left=.22,right=.97)
ss=s.iloc[1:]; y=np.arange(3);ax.errorbar(ss.family_weighted_savings,y,xerr=[ss.family_weighted_savings-ss.ci_low,ss.ci_high-ss.family_weighted_savings],fmt='o',color=BLUE,capsize=3,label='Stratified 95% CI');bb=b.iloc[1:];ax.errorbar(bb['mean'],y+.17,xerr=[bb['mean']-bb.ci95_low,bb.ci95_high-bb['mean']],fmt='s',color=ORANGE,capsize=3,label='Seed-block 95% CI');ax.set_yticks(y+.08,[NAMES[k] for k in ss.algorithm]);ax.invert_yaxis();zero(ax);ax.set_xlabel('Family-weighted mean comparison savings (%)');panel(ax,'(a) Bootstrap sensitivity (v2–v4)');ax.legend(frameon=False,fontsize=8,loc='upper right');ax.set_ylim(2.55,-.45);ax.set_xlim(-1.02,.22)
r=b.iloc[-1];ax2.axvspan(-1,1,color=LIGHT);ax2.axvline(-1,color=GRAY,ls='--');ax2.axvline(1,color=GRAY,ls='--');ax2.axvline(0,color=GRAY,lw=.8);ax2.errorbar(r['mean'],0,xerr=[[r['mean']-r.t90_low],[r.t90_high-r['mean']]],fmt='o',color=BLUE,capsize=5);ax2.set_yticks([0],['SAPS v4']);ax2.set_ylim(-.65,.65);ax2.set_xlim(-1.15,1.15);ax2.set_xticks([-1,-.5,0,.5,1]);ax2.set_xlabel('Mean comparison savings (%)');panel(ax2,'(b) TOST: 90% t interval and ±1% margin');ax2.text(0,.35,f'90% CI [{r.t90_low:.4f}%, {r.t90_high:.4f}%]',ha='center',fontsize=8.5);ax2.text(0,-.38,'Both one-sided p-values < 0.001',ha='center',fontsize=8.5)
save(fig,4,'uncertainty_equivalence','Primary benchmark uncertainty. Panel (a) compares stratified and seed-block percentile bootstrap 95% intervals (10,000 replicates; seed 22001). SAPS v1, whose mean savings are −86.37%, is omitted from the magnified panel and retained in Table 3. Panel (b) shows the SAPS v4 90% t interval and the ±1 percentage-point margin fixed before the retrospective TOST calculation; 30 seed blocks, conditional on fixed families and assumptions. No equivalence claim extends to runtime or individual inputs.')
# 5 ablations
fig,(ax,ax2)=plt.subplots(1,2,figsize=(7.15,4.5),gridspec_kw={'width_ratios':[1.2,1]});fig.subplots_adjust(wspace=.55,left=.25,right=.97)
q=ab.set_index('variant').loc[['full','no_feedback','no_equal_fraction','no_partition_cmp','pivot_only','partition_only']]; y=np.arange(len(q));ax.errorbar(q.gain,y,xerr=[q.gain-q.ci_low,q.ci_high-q.gain],fmt='o',color=BLUE,capsize=3);ax.set_yticks(y,[V[k] for k in q.index],fontsize=8);ax.invert_yaxis();zero(ax);ax.set_xlabel('Mean savings (%)');panel(ax,'(a) Feature / action ablation');ax.set_xlim(-.09,.28)
q=ab.set_index('variant').loc[['threshold64','full','threshold512','threshold2048']];x=np.arange(4);ax2.errorbar(x,q.gain,yerr=[q.gain-q.ci_low,q.ci_high-q.gain],fmt='o-',color=BLUE,capsize=3);ax2.axhline(0,color=GRAY,ls='--',lw=.8);ax2.set_xticks(x,['64','128*','512','2,048']);ax2.set_ylabel('Mean savings (%)');ax2.set_xlabel('Minimum adaptive size');panel(ax2,'(b) Threshold sensitivity');ax2.grid(axis='y',alpha=.15);ax2.text(.5,-.22,'*Frozen threshold',transform=ax2.transAxes,ha='center',fontsize=8)
fig.text(.25,.015,'Risk removal: −2.2993% savings (95% CI −2.4968 to −2.0886%);\nnondefault actions: 3,764 without penalty vs 847 with penalty.',fontsize=8.2,ha='left')
fig.subplots_adjust(bottom=.24)
save(fig,5,'ablation_sensitivity','Explanatory evaluation on 66 matched inputs at n = 10,000. Intervals are unadjusted exploratory stratified bootstrap 95% intervals. Feature removal retrains the original learner; action ablation remaps the fixed tree. Risk removal is reported separately to preserve the panel scale. No retuning follows these results.')
# 6 movement and ratio curve exact measured counts
fig,(ax,ax2)=plt.subplots(1,2,figsize=(7.15,3.7),gridspec_kw={'width_ratios':[1,1.25]});fig.subplots_adjust(wspace=.43,bottom=.22)
base=m.set_index('algorithm').loc['bm_split_end'];v4=m.set_index('algorithm').loc['saps_v4'];change=100*(v4[['comparisons','writes','swaps']]/base[['comparisons','writes','swaps']]-1);ax.barh([0,1,2],change,color=[BLUE,ORANGE,ORANGE]);ax.set_yticks([0,1,2],['Comparisons','Array writes','Swaps']);ax.invert_yaxis();zero(ax);ax.set_xlabel('Aggregate change (%)');panel(ax,'(a) Operation counts');ax.set_xlim(-.5,4.35)
for i,val in enumerate(change):ax.text(max(val,0)+.12,i,f'{val:+.2f}%',va='center',fontsize=8)
piv=runs.pivot(index=['root','kind'],columns='algorithm',values=['comparisons','writes']); C0=piv['comparisons']['bm_split_end'].to_numpy();C1=piv['comparisons']['saps_v4'].to_numpy();W0=piv['writes']['bm_split_end'].to_numpy();W1=piv['writes']['saps_v4'].to_numpy();weights=1/piv.reset_index()['kind'].map(piv.reset_index()['kind'].value_counts()).to_numpy()/12
rstar=(W1-W0).sum()/(C0-C1).sum();fn=lambda r:np.sum(weights*100*(1-(r*C1+W1)/(r*C0+W0)));rstar2=brentq(fn,1,1000);assert abs(rstar-29.4363)<.001 and abs(rstar2-59.1652)<.001
xx=np.geomspace(1,1000,300);agg=[100*(1-(r*C1+W1).sum()/(r*C0+W0).sum()) for r in xx];fw=[fn(r) for r in xx];ax2.plot(xx,agg,color=BLUE,label='Aggregate');ax2.plot(xx,fw,color=ORANGE,ls='--',label='Family-weighted');ax2.axhline(0,color=GRAY,lw=.8);ax2.axvline(rstar,color=BLUE,lw=.8,ls=':');ax2.axvline(rstar2,color=ORANGE,lw=.8,ls=':');ax2.set_xscale('log');ax2.set_xlabel('Comparison / write cost ratio');ax2.set_ylabel('Modeled savings (%)');panel(ax2,'(b) Two-operation cost model');ax2.legend(frameon=False,fontsize=8,loc='lower right');ax2.text(30,-.42,'29.44',rotation=90,color=BLUE,fontsize=8,ha='right');ax2.text(60,-.42,'59.17',rotation=90,color=ORANGE,fontsize=8,ha='left');ax2.set_ylim(-1.05,.10)
save(fig,6,'movement_break_even','Primary benchmark data movement and analytical cost sensitivity. Operation changes use aggregate counts; swaps are included in array writes and must not be added to writes. Modeled savings use J = rC + W, excluding sample writes, inference, feedback arithmetic and machine-level effects. Break-even ratios are 29.44 (aggregate) and 59.17 (family-weighted); these are not measured execution times.')
# 7 stress + tails
fig,(ax,ax2)=plt.subplots(1,2,figsize=(7.15,4.15),gridspec_kw={'width_ratios':[1.15,1]});fig.subplots_adjust(wspace=.58,left=.23,right=.97,bottom=.18)
order=['biased_distinct','low_shuffle','low_alternate','mid_shuffle','mid_alternate','high_shuffle','high_alternate'];labels=['Biased distinct','5% shuffled','5% alternating','8% shuffled','8% alternating','25% shuffled','25% alternating'];y=np.arange(7)
for n,col,off in [(1000,BLUE,-.18),(10000,ORANGE,.18)]:
 q=st[st.n==n].set_index('kind').loc[order];ax.barh(y+off,q.mean_gain,height=.32,color=col,label=f'n = {n:,}')
ax.set_yticks(y,labels,fontsize=8);ax.invert_yaxis();zero(ax);ax.set_xlabel('Mean comparison savings (%)');panel(ax,'(a) Static stress tests');ax.legend(frameon=False,fontsize=7.5,loc='upper right');ax.set_xlim(-.9,1.12)
for ds,col,label in [('step10',BLUE,'Primary (186)'),('step11',ORANGE,'Ablation (66)')]:
 v=np.sort(tail[tail.dataset==ds].deterioration.to_numpy()); pos=v[v>0]; x=np.r_[0,pos]; surv=np.r_[len(pos)/len(v),np.arange(len(pos),0,-1)/len(v)]*100;ax2.step(x,surv,where='pre',color=col,label=label);ax2.scatter(pos[-1],100/len(v),color=col,s=18,zorder=4)
ax2.set_xlabel('Observed deterioration (%)');ax2.set_ylabel('Inputs at or above loss (%)');ax2.set_xlim(0,8);ax2.set_ylim(0,20);ax2.legend(frameon=False,fontsize=8);ax2.grid(alpha=.15);panel(ax2,'(b) Empirical loss tails');ax2.annotate('7.44%',(7.4446,100/186),xytext=(5.15,4),arrowprops=dict(arrowstyle='-',color=GRAY),fontsize=8);ax2.annotate('1.43%',(1.4331,100/66),xytext=(2.0,7),arrowprops=dict(arrowstyle='-',color=GRAY),fontsize=8)
save(fig,7,'stress_tail_risk','Static policy-targeted stress tests and observed deterioration tails. Panel (a) uses five constructed instances per size and generator (70 inputs total). Panel (b) shows positive deterioration frequencies, using all inputs as denominators; Step 10 and Step 11 are not pooled. Both maximum historical losses occur on Zipf-like inputs. No claim of complete adaptive-comparator adversarial coverage.')
(P/'captions.json').write_text(json.dumps(captions,indent=2))
print('Generated',len(captions),'figures; break-even',rstar,rstar2)
