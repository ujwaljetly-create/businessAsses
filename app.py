"""BusinessAsses Flask consultant workspace."""
import os
from pathlib import Path
from flask import Flask,Response,abort,flash,redirect,render_template,request,send_file,url_for
from dotenv import load_dotenv
from engine import analyze,amount,financials
from graph import mermaid
from presentation import build_pitch
from storage import Store,slug

load_dotenv()
app=Flask(__name__)
app.secret_key=os.getenv('FLASK_SECRET_KEY','dev-change-before-deploy')
app.config['MAX_CONTENT_LENGTH']=65536
store=Store(os.getenv('DATA_DIR',str(Path(__file__).parent/'data')))

def case_or_404(ident):
    case=store.get(str(ident))
    if not case:abort(404)
    return case

@app.get('/')
def index():
    return render_template('index.html',cases=store.list_cases())

@app.post('/cases')
def create_case():
    name=request.form.get('name','').strip()[:150]
    domain=request.form.get('domain','').strip()[:100]
    if not name or not domain:
        flash('Client name and industry are required.','error')
        return redirect(url_for('index'))
    inp={k:request.form.get(k,'').strip()[:5000] for k in
         ('processes','pain_areas','manual_tasks','tech_stack','notes')}
    inp.update(name=name,domain=domain,
               currency=request.form.get('currency','CAD') if request.form.get('currency') in
                   ('CAD','USD','GBP','EUR') else 'CAD',
               hourly_rate=amount(request.form.get('hourly_rate',30)),
               employees=amount(request.form.get('employees',5)))
    ident=store.create(inp)
    return redirect(url_for('view_case',ident=ident))

@app.get('/cases/<uuid:ident>')
def view_case(ident):
    case=case_or_404(ident)
    totals=financials(case['analysis']) if case['analysis'] else None
    return render_template('case.html',case=case,totals=totals,
                           memories=store.memories_for(case['domain']))

@app.post('/cases/<uuid:ident>/analyze')
def analyze_case(ident):
    case=case_or_404(ident)
    try:
        prior=[m['text'] for m in store.memories_for(case['domain'])]
        data=analyze(case['inputs'],prior)
        store.save_analysis(str(ident),data)
        if request.form.get('share_patterns')=='yes' and data.get('industry_patterns'):
            store.remember(case['domain'],str(ident),
                           '\n'.join('- '+s for s in data['industry_patterns']))
        flash('AI assessment and Markdown report saved.','success')
    except Exception as exc:
        app.logger.exception('Assessment generation failed')
        flash(f'Assessment failed: {str(exc)[:220]}','error')
    return redirect(url_for('view_case',ident=ident))

@app.post('/cases/<uuid:ident>/customize')
def customize_case(ident):
    case=case_or_404(ident)
    if not case['analysis']:abort(400)
    data=case['analysis']
    chosen=set(request.form.getlist('selected'))
    for s in data.get('solutions',[]):
        sid=s['id']
        s['selected']=sid in chosen
        for k in ('hours_saved_monthly','monthly_savings','build_cost',
                  'monthly_operating_cost','setup_price','monthly_price'):
            s[k]=amount(request.form.get(f'{sid}_{k}',s[k]))
    store.save_analysis(str(ident),data)
    flash('Selected scope, pricing, economics and report updated.','success')
    return redirect(url_for('view_case',ident=ident))

@app.get('/cases/<uuid:ident>/report.md')
def report(ident):
    case=case_or_404(ident)
    if not case['analysis']:abort(404)
    path=store.save_analysis(str(ident),case['analysis'])
    return send_file(path,as_attachment=True,download_name=f'{slug(case["name"])}-assessment.md',
                     mimetype='text/markdown')

@app.get('/cases/<uuid:ident>/pitch.pptx')
def pitch(ident):
    case=case_or_404(ident)
    if not case['analysis']:abort(404)
    return send_file(build_pitch(case,financials(case['analysis'])),
                     as_attachment=True,download_name=f'{slug(case["name"])}-pitch.pptx',
                     mimetype='application/vnd.openxmlformats-officedocument.presentationml.presentation')

@app.get('/cases/<uuid:ident>/graph.mmd')
def graph_export(ident):
    case=case_or_404(ident)
    if not case['analysis']:abort(404)
    return Response(mermaid(case),mimetype='text/plain',
                    headers={'Content-Disposition':
                             f'attachment; filename="{slug(case["name"])}-graph.mmd"'})

if __name__=='__main__':
    app.run(debug=os.getenv('FLASK_DEBUG')=='1')
