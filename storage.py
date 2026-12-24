"""Local SQLite client assessments and opt-in Markdown industry knowledge."""
import json
import re
import sqlite3
import uuid
from datetime import datetime,timezone
from pathlib import Path

def slug(s):
    return re.sub('[^a-z0-9]+','-',str(s).lower()).strip('-')[:70] or 'general'

def timestamp():
    return datetime.now(timezone.utc).isoformat()

class Store:
    def __init__(self,root):
        self.root=Path(root).resolve()
        self.root.mkdir(parents=True,exist_ok=True)
        self.db=self.root/'app.db'
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS cases (
               id TEXT PRIMARY KEY,name TEXT NOT NULL,domain TEXT NOT NULL,
               inputs TEXT NOT NULL,analysis TEXT,created_at TEXT NOT NULL,
               updated_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS memories (
               id TEXT PRIMARY KEY,domain TEXT NOT NULL,case_id TEXT NOT NULL,
               text TEXT NOT NULL,created_at TEXT NOT NULL);
            """)

    def connect(self):
        db=sqlite3.connect(self.db)
        db.row_factory=sqlite3.Row
        return db

    def create(self,data):
        ident=str(uuid.uuid4())
        created=timestamp()
        with self.connect() as db:
            db.execute('INSERT INTO cases VALUES (?,?,?,?,?,?,?)',
                       (ident,data['name'],data['domain'],json.dumps(data),
                        None,created,created))
        return ident

    def get(self,ident):
        with self.connect() as db:
            row=db.execute('SELECT * FROM cases WHERE id=?',(ident,)).fetchone()
        if not row:return None
        case=dict(row)
        case['inputs']=json.loads(case['inputs'])
        case['analysis']=json.loads(case['analysis']) if case['analysis'] else None
        return case

    def list_cases(self):
        with self.connect() as db:
            return [dict(r) for r in db.execute(
                'SELECT id,name,domain,created_at,updated_at FROM cases ORDER BY updated_at DESC')]

    def save_analysis(self,ident,data):
        case=self.get(ident)
        if not case:raise KeyError(ident)
        with self.connect() as db:
            db.execute('UPDATE cases SET analysis=?,updated_at=? WHERE id=?',
                       (json.dumps(data),timestamp(),ident))
        path=self.root/'reports'/f'{ident}.md'
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(markdown(case['inputs'],data),encoding='utf-8')
        return path

    def memories_for(self,domain,limit=6):
        with self.connect() as db:
            return [dict(r) for r in db.execute(
                'SELECT text,case_id FROM memories WHERE domain=? ORDER BY created_at DESC LIMIT ?',
                (slug(domain),limit))]

    def remember(self,domain,case_id,text):
        with self.connect() as db:
            db.execute('INSERT INTO memories VALUES (?,?,?,?,?)',
                       (str(uuid.uuid4()),slug(domain),case_id,text[:4000],timestamp()))
        folder=self.root/'knowledge'/slug(domain)
        folder.mkdir(parents=True,exist_ok=True)
        (folder/f'{case_id}.md').write_text(text[:4000],encoding='utf-8')

def markdown(inputs,data):
    from engine import financials
    money=inputs.get('currency','CAD')
    lines=[f'# AI Opportunity Assessment: {inputs["name"]}',
           f'\nIndustry: {inputs["domain"]} | Currency: {money}',
           '\n## Current processes',inputs.get('processes') or 'Not specified',
           '\n## Executive summary',data.get('executive_summary',''),
           '\n## Pain points (validate estimates)']
    for p in data.get('pain_points',[]):
        lines.append(f'- **{p.get("title","")}** ({p.get("source","hypothesis")}): {p.get("description","")} | Estimated monthly overhead: {money} {p.get("monthly_cost",0):,.0f}')
    lines.append('\n## Selected AI and automation solutions')
    for s in data.get('solutions',[]):
        if not s.get('selected'):continue
        lines.extend([f'### {s.get("name","")}',s.get('description',''),
                      f'- Related pains: {", ".join(s.get("pain_ids",[]))}',
                      f'- Monthly hours saved: {s.get("hours_saved_monthly",0)}',
                      f'- Monthly client value: {money} {s.get("monthly_savings",0):,.2f}',
                      f'- Setup fee: {money} {s.get("setup_price",0):,.2f}',
                      f'- Monthly subscription: {money} {s.get("monthly_price",0):,.2f}',
                      f'- Your build cost: {money} {s.get("build_cost",0):,.2f}',
                      f'- Your monthly running cost: {money} {s.get("monthly_operating_cost",0):,.2f}'])
    t=financials(data)
    lines.extend(['\n## Selected-scope financial summary',
                  f'- Client value per month: {money} {t["monthly_savings"]:,.2f}',
                  f'- Client net benefit per month: {money} {t["monthly_client_net_benefit"]:,.2f}',
                  f'- Your monthly gross profit: {money} {t["monthly_provider_gross_profit"]:,.2f}',
                  f'- Your year-one gross profit: {money} {t["year_one_provider_gross_profit"]:,.2f}',
                  '\n## Assumptions and questions'])
    for x in data.get('assumptions',[]):lines.append(f'- Assumption: {x}')
    for x in data.get('validation_questions',[]):lines.append(f'- Validate: {x}')
    lines.append('\n*Estimates are unverified and may not represent real payroll savings.*')
    return '\n'.join(lines)+'\n'
