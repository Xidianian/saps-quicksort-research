from pathlib import Path
import json,csv
P=Path(__file__).resolve().parent
D=P/'source_data'; S=P/'supplement'
a=json.loads((D/'step07bcd_summary.json').read_text());b=json.loads((D/'step08fj_summary.json').read_text());
rows=[]
for k,v in a['policies'].items():
 model,split=k.split('/');rows.append(dict(model=model,split=split,absolute_cost_mape_pct=v.get('cost_mape_pct'),mean_acquisition_comparisons=v['pilot'],mean_savings_pct=v['gain_pct'],mean_regret_pct=v['regret_pct']))
with (S/'TableS1_pilot_prediction_decision.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
rows=[]
for k,v in b['prediction'].items():
 model,split=k.split('/');rows.append(dict(model=model,split=split,**v))
with (S/'TableS2_feedback_prediction_decision.csv').open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
cap=json.loads((P/'captions.json').read_text());(P/'Figure_Captions.md').write_text('\n\n'.join(f'**{k}.** {v}' for k,v in cap.items())+'\n')
