"""Client-facing PowerPoint pitch excluding provider costs and margins."""
from io import BytesIO
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor

def build_pitch(case,totals):
    prs=Presentation()
    prs.slide_width=Inches(13.333)
    prs.slide_height=Inches(7.5)
    navy=RGBColor(12,23,43)
    def slide(title,items):
        s=prs.slides.add_slide(prs.slide_layouts[6])
        s.background.fill.solid()
        s.background.fill.fore_color.rgb=navy
        titlebox=s.shapes.add_textbox(Inches(.8),Inches(.5),Inches(11.8),Inches(1.15))
        p=titlebox.text_frame.paragraphs[0]
        p.text=title;p.font.size=Pt(30);p.font.bold=True;p.font.color.rgb=RGBColor(255,255,255)
        body=s.shapes.add_textbox(Inches(.9),Inches(1.85),Inches(11.6),Inches(4.95))
        body.text_frame.word_wrap=True
        for i,item in enumerate(items):
            p=body.text_frame.paragraphs[0] if i==0 else body.text_frame.add_paragraph()
            p.text=str(item)[:280];p.font.size=Pt(20)
            p.font.color.rgb=RGBColor(218,240,243);p.space_after=Pt(18)
    a=case['analysis']; c=case['inputs'].get('currency','CAD')
    slide(f'AI opportunity roadmap | {case["name"]}',
          [case['domain'],'Confidential working proposal • All estimates require validation'])
    slide('Operational opportunity',[a.get('executive_summary','')]+
          [f'{p.get("title","")}: {p.get("description","")[:110]}' for p in a.get('pain_points',[])[:3]])
    for s in [x for x in a.get('solutions',[]) if x.get('selected')][:8]:
        slide(s['name'],[s.get('description',''),
                         f'Estimated hours recovered monthly: {s.get("hours_saved_monthly",0):,.0f}',
                         f'Estimated business value/month: {c} {s.get("monthly_savings",0):,.0f}',
                         f'Indicative implementation: {s.get("implementation_weeks",0):g} weeks'])
    slide('Indicative investment & return',[
        f'One-time setup fee: {c} {totals["setup_price"]:,.0f}',
        f'Monthly managed service: {c} {totals["monthly_price"]:,.0f}',
        f'Estimated total monthly value: {c} {totals["monthly_savings"]:,.0f}',
        f'Estimated net monthly benefit: {c} {totals["monthly_client_net_benefit"]:,.0f}'])
    slide('Recommended next steps',[
        '1. Validate processes, input volumes and true costs',
        '2. Pilot a prioritized workflow with measured KPIs',
        '3. Review privacy, access, and human approval controls',
        '4. Agree commercial terms, delivery scope and timeline'])
    stream=BytesIO();prs.save(stream);stream.seek(0)
    return stream
