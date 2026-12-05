from pathlib import Path
import json,fitz
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from reportlab.lib.pagesizes import A4
from io import BytesIO
p=Path(__file__).resolve().parent; captions=json.loads((p/'captions.json').read_text()); result=fitz.open()
for i,src in enumerate(sorted((p/'figures').glob('*.pdf')),1):
 buf=BytesIO();c=canvas.Canvas(buf,pagesize=A4);w,h=A4;c.setFont('Helvetica-Bold',15);c.drawString(42,h-45,f'Figure {i}');c.setFont('Helvetica',9.5);cap=captions[f'Figure {i}'].replace('−','-').replace('–','-').replace('±','+/-').replace('·','|');lines=simpleSplit(cap,'Helvetica',9.5,w-84);y=140
 for line in lines:c.drawString(42,y,line);y-=13
 c.setFont('Helvetica',8);c.drawString(42,38,'SAPS | Step 13 | Publication figures');c.showPage();c.save();base=fitz.open(stream=buf.getvalue(),filetype='pdf');result.insert_pdf(base);page=result[-1];d=fitz.open(src);page.show_pdf_page(fitz.Rect(32,70,w-32,h-190),d,0,keep_proportion=True);d.close();base.close()
result.save(p/'Publication_Figures.pdf');result.close()
