"""Export a lightweight relationship knowledge graph as Mermaid source."""
import re

def safe_label(value):
    return re.sub(r'[^A-Za-z0-9 ,._/-]','',str(value))[:80]

def mermaid(case):
    analysis=case.get('analysis') or {}
    lines=['flowchart LR',f'  CLIENT["{safe_label(case["name"])}"]']
    pains=analysis.get('pain_points',[])[:20]
    for i,p in enumerate(pains):
        lines.extend([f'  P{i}["{safe_label(p.get("title","Pain"))}"]',f'  CLIENT --> P{i}'])
    for j,s in enumerate(analysis.get('solutions',[])[:20]):
        lines.append(f'  S{j}["{safe_label(s.get("name","Solution"))}"]')
        for i,p in enumerate(pains):
            if p.get('id') in s.get('pain_ids',[]):
                lines.append(f'  P{i} --> S{j}')
    return '\n'.join(lines)+'\n'
