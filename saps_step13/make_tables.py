from pathlib import Path
import pandas as pd, numpy as np
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
P=Path(__file__).resolve().parent; D=P/'source_data'; O=P/'tables'; O.mkdir(exist_ok=True)
L=lambda n:pd.read_csv(D/(n+'.csv'))
s=L('core_statistics'); m=L('core_movement'); f=L('core_family'); a=L('ablation_summary'); b=L('block_statistics'); st=L('stress_summary'); t=L('tail_family'); tail=L('tail_pairs');
N={'saps_v1_corrected':'SAPS v1','saps_v2_p23':'SAPS v2','saps_v3_active':'SAPS v3','saps_v4':'SAPS v4','bm_split_end':'BM'}
F={'random':'Random','sorted':'Sorted','reversed':'Reverse sorted','nearly_sorted':'Nearly sorted','organ_pipe':'Organ pipe','sawtooth':'Sawtooth','sqrt_dup':'Duplicate-rich','all_equal':'All equal','alternating':'Alternating','zipf':'Zipf-like','runs':'Sorted runs','mixed':'Mixed structure'}
V={'bm':'BM','full':'Frozen v4','no_feedback':'No feedback','no_equal_fraction':'No equal fraction','no_partition_cmp':'No comparison ratio','no_risk':'No risk penalty','threshold64':'Threshold 64','threshold512':'Threshold 512','threshold2048':'Threshold 2,048','pivot_only':'Pivot only','partition_only':'Partition only'}
pct=lambda x:f'{x:+.4f}' if x!=0 else '0.0000'
ci=lambda lo,hi:f'[{lo:+.4f}, {hi:+.4f}]'
num=lambda x:f'{x:,.2f}'
entries=[]
def add(title,headers,rows,note):entries.append((title,headers,rows,note))
add('Experimental design and evidence hierarchy',['Evaluation','Inputs','Size(s)','Stochastic seeds','Runs','Role'],[
['Primary (Step 10)','186','10,000','20001–20030','930','Primary comparison'],['Ablation (Step 11)','66','10,000','23001–23010','726','Explanatory'],['Stress (Step 12)','70','1,000; 10,000','24001–24005','140','Static targeted stress'],['Equivalence (Step 12)','30 blocks','10,000','Archived Step 10','0 new','Retrospective TOST']], 'Primary and ablation: six deterministic and six stochastic families; deterministic inputs repeat by design. Stress: seven constructed families, five seeds per size. Runs are executions, not independent observations. Another 264 earlier baseline runs are descriptive only. No optimized runtime or large-scale validation.')
rows=[]; mm=m.set_index('algorithm'); ss=s.set_index('algorithm');
for k in ['bm_split_end',*list(s.algorithm)]:
 r=mm.loc[k]; q=ss.loc[k] if k in ss.index else None
 rows.append([N[k],num(r.comparisons),num(r.writes),num(r.swaps),pct(q.family_weighted_savings) if q is not None else '0.0000',f'{int(q.wins)} / {int(q.ties)} / {int(q.losses)}' if q is not None else '—',f'{q.worst_deterioration:.4f}' if q is not None else '—'])
add('Primary comparative performance',['Algorithm','Mean comparisons','Mean writes','Mean swaps','Savings (%)','Win / tie / loss','Worst loss (%)'],rows,'186 matched inputs per algorithm (n = 10,000). Operation means weight each input equally; comparison savings weight the 12 families equally. Win/tie/loss uses comparison counts. Worst loss is an observed individual maximum, not a theoretical bound. BM: controlled guarded Bentley–McIlroy adaptation.')
rows=[]
for _,r in s.iterrows():
 q=b[b.algorithm==r.algorithm].iloc[0];rows.append([N[r.algorithm],pct(r.family_weighted_savings),ci(r.ci_low,r.ci_high),ci(q.ci95_low,q.ci95_high),f'{r.p_holm:.3g}',f'{r.rank_biserial:+.4f}',str(int(r.stochastic_nonzero))])
add('Statistical uncertainty and equivalence',['Algorithm','Savings (%)','Stratified 95% CI','Seed-block 95% CI','Holm p','Rank-biserial','Nonzero pairs'],rows,'Bootstrap: 10,000 draws, seed 22001. Both CI estimands condition on fixed input families; deterministic cases fixed. Wilcoxon: 180 stochastic pairs, ties removed; pooled sensitivity analysis. Rank-biserial sign favors SAPS when positive. SAPS v4 TOST (30 seed blocks, df=29, ±1 pp): lower t=31.4613, p=2.879×10⁻²⁴; upper t=−29.7566, p=1.382×10⁻²³; 90% t CI [−0.0277%, +0.0834%]. Retrospective analysis; margin fixed before TOST, after primary results known. Conditional mean comparison equivalence only.')
rows=[]; q=f.pivot(index='kind',columns='algorithm',values='mean_savings'); cnt=f.groupby('kind').n.first()
for k in F:rows.append([F[k],str(int(cnt[k])),*[pct(q.loc[k,col]) for col in s.algorithm]])
add('Family-level primary comparison savings (%)',['Input family','Inputs','SAPS v1','SAPS v2','SAPS v3','SAPS v4'],rows,'Positive values favor SAPS against BM. Each cell reports a within-family mean of paired percentage savings. Deterministic cases have one input; stochastic families have 30. No family-specific significance claims.')
rows=[]; ref=a[a.variant=='bm'].iloc[0]
for _,r in a.iterrows():rows.append([V[r.variant],pct(r.gain),ci(r.ci_low,r.ci_high),f'{int(r.changes):,}',f'{100*(r.mean_writes/ref.mean_writes-1):+.2f}',f'{-r.worst:.4f}' if r.worst<0 else '0.0000'])
add('Ablation and sensitivity results',['Condition','Savings (%)','95% CI','Nondefault actions','Write change (%)','Worst loss (%)'],rows,'66 matched inputs, 726 executions. Unadjusted exploratory stratified bootstrap intervals. Feature removal retrains; threshold changes preserve the tree; action remapping changes trajectories. Write changes use aggregate counts. Frozen threshold remains 128.')
rows=[]; kinds=['biased_distinct','low_shuffle','low_alternate','mid_shuffle','mid_alternate','high_shuffle','high_alternate']; labs=['Biased distinct','5% shuffled','5% alternating','8% shuffled','8% alternating','25% shuffled','25% alternating'];
for k,l in zip(kinds,labs):
 x=st[(st.kind==k)&(st.n==1000)].iloc[0];y=st[(st.kind==k)&(st.n==10000)].iloc[0];rows.append([l,pct(x.mean_gain),pct(y.mean_gain),f'{max(0,-min(x.min_gain,y.min_gain)):.4f}',str(int(x.actions+y.actions))])
add('Policy-targeted stress and tail-risk evidence',['Construction','Mean savings 1,000 (%)','Mean savings 10,000 (%)','Worst loss (%)','Nondefault actions'],rows,'Five inputs per generator-size cell; static policy-targeted constructions, not a complete McIlroy adaptive comparator adversary. Stress: 140 executions, no observed natural fallback or depth violations, worst loss 5.6756% (25% alternating, n=1,000, seed 24004). Primary worst loss 7.4446% (Zipf-like, seed 20028); ablation worst loss 1.4331% (Zipf-like, seed 23006). Primary 34/186 losses; ablation 7/66. Mean equivalence does not imply individual-input equivalence.')
# one table per page; native editable Word tables plus CSV equivalents
for i,(title,headers,rows,note) in enumerate(entries,1):pd.DataFrame(rows,columns=headers).to_csv(O/f'Table{i:02d}.csv',index=False)
doc=Document();sec=doc.sections[0];sec.page_width=Inches(11.7);sec.page_height=Inches(8.3);sec.top_margin=Inches(.75);sec.bottom_margin=Inches(.7);sec.left_margin=Inches(.78);sec.right_margin=Inches(.78)
style=doc.styles['Normal'];style.font.name='Calibri';style.font.size=Pt(11);style.paragraph_format.space_after=Pt(6)
head=sec.header.paragraphs[0];head.text='SAPS  |  Manuscript tables  |  Step 13';head.runs[0].font.size=Pt(9);head.runs[0].font.color.rgb=RGBColor.from_string('627383')
foot=sec.footer.paragraphs[0];foot.alignment=WD_ALIGN_PARAGRAPH.RIGHT;foot.add_run('Step 13 • ');fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');foot._p.append(fld)
for i,(title,headers,rows,note) in enumerate(entries,1):
 if i>1:doc.add_page_break()
 p=doc.add_paragraph();r=p.add_run(f'Table {i}. {title}');r.bold=True;r.font.size=Pt(16);r.font.color.rgb=RGBColor.from_string('1F3D54');p.paragraph_format.space_after=Pt(13)
 table=doc.add_table(rows=1,cols=len(headers));table.alignment=WD_TABLE_ALIGNMENT.CENTER;table.autofit=False
 widths=[2.05]+[(10.14-2.05)/(len(headers)-1)]*(len(headers)-1)
 if i==3:widths=[1.1,1.0,2.1,2.1,1.1,1.2,1.54]
 for col,w in zip(table.columns,widths):col.width=Inches(w)
 for j,txt in enumerate(headers):table.rows[0].cells[j].text=txt
 for row in rows:
  cells=table.add_row().cells
  for j,txt in enumerate(row):cells[j].text=str(txt)
 for ri,row in enumerate(table.rows):
  for j,cell in enumerate(row.cells):
   cell.width=Inches(widths[j]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   tcPr=cell._tc.get_or_add_tcPr();shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'1F3D54' if ri==0 else 'F1F5F8' if ri%2==0 else 'FFFFFF');tcPr.append(shade)
   for p in cell.paragraphs:
    p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(4);p.alignment=WD_ALIGN_PARAGRAPH.LEFT if j==0 else WD_ALIGN_PARAGRAPH.CENTER
    for r in p.runs:r.font.size=Pt(10);r.bold=ri==0;r.font.color.rgb=RGBColor.from_string('FFFFFF' if ri==0 else '202D38')
 p=doc.add_paragraph();p.paragraph_format.space_before=Pt(12);r=p.add_run('Note. ');r.bold=True;p.add_run(note)
 for r in p.runs:r.font.size=Pt(10)
doc.save(P/'Manuscript_Tables.docx')
# supplementary markdown for text and LaTeX workflow
with (P/'Manuscript_Tables.md').open('w') as out:
 for i,(title,h,rows,note) in enumerate(entries,1):
  out.write(f'## Table {i}. {title}\n\n| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n')
  for row in rows:out.write('| '+' | '.join(row)+' |\n')
  out.write('\nNote. '+note+'\n\n')
print('Created six tables')
