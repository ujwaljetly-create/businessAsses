import uuid
from engine import financials
from storage import Store

def test_store(tmp_path):
    store=Store(tmp_path)
    ident=store.create({'name':'Acme','domain':'Dental clinic','processes':'Calls'})
    assert store.get(ident)['name']=='Acme'
    a={'executive_summary':'Test','pain_points':[],'solutions':[]}
    assert store.save_analysis(ident,a).exists()
    store.remember('Dental clinic',ident,'- Appointment followups')
    assert len(store.memories_for('Dental clinic'))==1
    assert store.memories_for('Restaurant')==[]

def test_financials():
    a={'solutions':[{'selected':True,'monthly_savings':1000,'build_cost':250,
      'monthly_operating_cost':50,'setup_price':500,'monthly_price':200,
      'hours_saved_monthly':10},{'selected':False,'monthly_savings':10000}]}
    t=financials(a)
    assert t['monthly_provider_gross_profit']==150
    assert t['year_one_provider_gross_profit']==2050
    assert t['year_one_client_net_benefit']==9100

def test_flask_create(tmp_path,monkeypatch):
    import app as web
    monkeypatch.setattr(web,'store',Store(tmp_path))
    web.app.config.update(TESTING=True)
    client=web.app.test_client()
    response=client.post('/cases',data={'name':'Demo','domain':'Dental clinic'},follow_redirects=True)
    assert response.status_code==200
    assert b'Demo' in response.data
    assert client.get('/cases/'+str(uuid.uuid4())).status_code==404
