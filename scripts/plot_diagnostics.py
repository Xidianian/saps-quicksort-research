from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parents[1]/'saps_step22';fig=P/'figures';fig.mkdir(exist_ok=True)
s=pd.read_csv(P/'diagnostic_session_summary.csv');q=s[s.rule=='all'];clean=s[s.rule=='no_switch'];plt.rcParams.update({'font.family':'serif','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'});f,ax=plt.subplots(1,2,figsize=(10,4.2),layout='constrained');blue='#164c80';orange='#b65a12'
for col,label,c in [('v4_vs_BM','SAPS vs BM',blue),('forced_vs_BM','Forced A0 vs BM',orange)]:ax[0].plot(q.session,q[col],marker='o',label=label,color=c);ax[0].plot(clean.session,clean[col],linestyle=':',color=c,alpha=.6)
ax[0].axhline(0,color='black',lw=.8);ax[0].set(title='(a) Repeated-session runtime savings',xlabel='Fresh subprocess session',ylabel='Equal-family mean savings (%)',xticks=range(1,7));ax[0].legend(frameon=False,fontsize=9);ax[0].grid(axis='y',alpha=.2)
for col,label,c in [('diagnostic_vs_v4','Diagnostic unrestricted vs SAPS',blue),('unforced_vs_forced','Diagnostic unrestricted vs forced A0',orange)]:ax[1].plot(q.session,q[col],marker='o',label=label,color=c)
ax[1].axhline(0,color='black',lw=.8);ax[1].set(title='(b) Diagnostic implementation contrasts',xlabel='Fresh subprocess session',ylabel='Equal-family mean savings (%)',xticks=range(1,7));ax[1].legend(frameon=False,fontsize=8);ax[1].grid(axis='y',alpha=.2)
for ext in ['png','svg']:f.savefig(fig/f'Fig14_runtime_diagnostics.{ext}',dpi=600)
plt.close(f)
