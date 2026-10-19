#!/usr/bin/env python3
"""Import project conversations from ChatGPT data-export ZIP or conversations.json.
Only selected conversations are written into the repository, never the account export.
"""
import argparse, datetime as dt, json, re, sys, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def load(path):
    if path.suffix.lower()=='.zip':
        with zipfile.ZipFile(path) as f:
            name=next((n for n in f.namelist() if Path(n).name=='conversations.json'),None)
            if not name: raise ValueError('conversations.json não encontrado neste ZIP')
            with f.open(name) as contents:return json.load(contents)
    return json.loads(path.read_text(encoding='utf-8'))

def stamp(ts):
    try:return dt.datetime.fromtimestamp(float(ts),dt.timezone.utc).isoformat(timespec='seconds') if ts else 'sem data'
    except (TypeError,ValueError,OverflowError):return str(ts)

def slug(v):return (re.sub(r'[^a-z0-9_-]+','-',str(v).lower()).strip('-') or 'untitled')[:64]

def parttext(v):
    if isinstance(v,str):return v
    if isinstance(v,dict):
        if isinstance(v.get('text'),str):return v['text']
        return '[Parte estruturada/não textual — consultar JSON]\n'+json.dumps(v,ensure_ascii=False,indent=2,default=str)
    return str(v)

def body(message):
    content=message.get('content') or {}
    if isinstance(content.get('parts'),list):return '\n\n'.join(map(parttext,content['parts']))
    if isinstance(content.get('text'),str):return content['text']
    return parttext(content) if content else '[Sem conteúdo textual]'

def save(c,number):
    title=c.get('title') or 'Sem título'; ident=c.get('id') or c.get('conversation_id') or str(number)
    basename=f'{slug(title)}-{slug(ident)[:28]}'
    raw=ROOT/'history/raw'/f'{basename}.json'; transcript=ROOT/'history/transcripts'/f'{basename}.md'
    raw.parent.mkdir(parents=True,exist_ok=True);transcript.parent.mkdir(parents=True,exist_ok=True)
    raw.write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    entries=[]
    for nodeid,node in (c.get('mapping') or {}).items():
        msg=(node or {}).get('message') or {}
        if not msg:continue
        author=msg.get('author') or {}
        entries.append((float(msg.get('create_time') or 0),str(nodeid),author.get('role') or 'unknown',author.get('name'),body(msg),(node or {}).get('parent')))
    entries.sort(key=lambda row:(row[0],row[1]))
    lines=[f'# {title}','','**Transcrição extraída da exportação oficial, incluindo ramos alternativos.**','',f'ID: `{ident}`. Mensagens: {len(entries)}.','',
           'Para metadados e partes multimodais consultar JSON anexo. Ficheiros binários podem exigir recuperação independente.','','---','']
    for when,nodeid,role,name,text,parent in entries:
        lines += [f'## {role}'+(f' ({name})' if name else '')+f' — {stamp(when)}','',f'Nó: `{nodeid}` · Pai: `{parent or ""}`','',text,'','---','']
    transcript.write_text('\n'.join(lines),encoding='utf-8')
    print(f'OK: {title} — {len(entries)} mensagens → {transcript.relative_to(ROOT)} e {raw.relative_to(ROOT)}')

def main():
    p=argparse.ArgumentParser(description='Converter conversas do projeto de export ChatGPT para Markdown + JSON')
    p.add_argument('export',type=Path)
    p.add_argument('--match',action='append',default=[])
    p.add_argument('--id',action='append',default=[])
    p.add_argument('--list',action='store_true')
    a=p.parse_args()
    convs=load(a.export.expanduser().resolve())
    if isinstance(convs,dict):convs=convs.get('conversations',[])
    if not isinstance(convs,list):raise ValueError('Formato de conversations.json não reconhecido')
    if a.list:
        for c in convs:print(str(c.get('id') or c.get('conversation_id'))+'\t'+str(c.get('title')))
        return
    words=[t.casefold() for t in (a.match or ['DUPLEX','Casa Palma'])]
    selected=[c for c in convs if ((c.get('id') or c.get('conversation_id')) in a.id if a.id else any(w in str(c.get('title') or '').casefold() for w in words))]
    if not selected:sys.exit('Nenhuma conversa encontrada. Use --list, seguido de --id ou --match.')
    if len(selected)>10 and not a.id:sys.exit(f'{len(selected)} conversas coincidem: escolha IDs com --list/--id para evitar importar material estranho ao projeto.')
    for i,c in enumerate(selected,1):save(c,i)
    print(f'Importadas {len(selected)} conversas; rever privacidade antes de publicar.')
if __name__=='__main__':main()
