"""Public portfolio demonstration of the two FastAPI task endpoints.

The visitor's small task list lives only in their browser's cookie. Each
request uses a fresh in-memory SQLite database. No source DB is opened.
"""
import base64
import binascii
from contextlib import closing
import json
import sqlite3

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, ValidationError, TypeAdapter

PORTFOLIO = "https://portfolio-drab-two-77ju61s0t2.vercel.app/"
COOKIE = "fastapi_demo_tasks"
MAX_TASKS = 8
MAX_COOKIE = 3500
NOTICE = "Учебное API. Используйте только вымышленные данные. Записи хранятся в cookie вашего браузера; SQLite используется в памяти в каждом запросе. Постоянной серверной базы нет."

class Task(BaseModel):
    id: int = Field(ge=1, le=MAX_TASKS)
    name: str = Field(min_length=1, max_length=80)
    description: str | None = Field(default=None, max_length=240)

class TaskId(BaseModel):
    ok: bool = True
    task_id: int

adapter = TypeAdapter(list[Task])
app = FastAPI(title="FastAPI — менеджер задач", version="1.0", description=NOTICE, docs_url=None, redoc_url=None)

def decode(cookie):
    if not cookie or len(cookie) > MAX_COOKIE:
        return []
    try:
        values = adapter.validate_json(base64.urlsafe_b64decode(cookie.encode()))
        if len(values) > MAX_TASKS or sorted(v.id for v in values) != list(range(1, len(values) + 1)):
            return []
        return values
    except (ValueError, ValidationError, binascii.Error):
        return []

def database(request: Request):
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT)")
    db.executemany("INSERT INTO tasks VALUES (?, ?, ?)", [(v.id, v.name, v.description) for v in decode(request.cookies.get(COOKIE))])
    return db

def records(db):
    return [dict(row) for row in db.execute("SELECT id, name, description FROM tasks ORDER BY id")]

@app.get("/tasks", response_model=list[Task], tags=["Задачи"], summary="Получить список задач")
def get_tasks(request: Request, response: Response):
    response.headers["Cache-Control"] = "private, no-store"
    with closing(database(request)) as db:
        return records(db)

@app.post("/tasks", response_model=TaskId, tags=["Задачи"], summary="Добавить задачу")
def add_task(request: Request, response: Response, name: str = Query(min_length=1, max_length=80), description: str | None = Query(default=None, max_length=240)):
    if not name.strip():
        raise HTTPException(422, "Название задачи не может быть пустым")
    with closing(database(request)) as db:
        if len(records(db)) >= MAX_TASKS:
            raise HTTPException(409, "Не более 8 демонстрационных задач. Очистите список в интерфейсе.")
        cursor = db.execute("INSERT INTO tasks(name, description) VALUES (?, ?)", (name.strip(), description))
        payload = base64.urlsafe_b64encode(json.dumps(records(db), ensure_ascii=False, separators=(",", ":")).encode()).decode()
        if len(payload) > MAX_COOKIE:
            raise HTTPException(409, "Список слишком большой. Очистите его в интерфейсе.")
        response.set_cookie(COOKIE, payload, httponly=True, secure=request.url.scheme == "https", samesite="strict", path="/")
        response.headers["Cache-Control"] = "private, no-store"
        return {"ok": True, "task_id": cursor.lastrowid}

@app.delete("/demo/session", include_in_schema=False)
def clear_demo(response: Response):
    response.delete_cookie(COOKIE, path="/", samesite="strict")
    response.headers["Cache-Control"] = "private, no-store"
    return {"ok": True}

@app.get("/docs", include_in_schema=False)
def swagger():
    doc = get_swagger_ui_html(openapi_url="/openapi.json", title="FastAPI · Swagger UI")
    header = '<div style="background:#0b1821;padding:14px 20px;color:#cadadf;font:14px system-ui"><a style="color:#9fe9c5;margin-right:20px" href="' + PORTFOLIO + '">← К портфолио</a><a style="color:#9fe9c5" href="/">Интерактивное демо</a></div>'
    return HTMLResponse(doc.body.decode().replace("<body>", "<body>" + header))

@app.get("/", include_in_schema=False, response_class=HTMLResponse)
def home():
    return HTML_PAGE.replace("__PORTFOLIO__", PORTFOLIO).replace("__NOTICE__", NOTICE)

HTML_PAGE = r"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>FastAPI · менеджер задач</title>
<style>
:root{color-scheme:dark;--bg:#081319;--panel:#10232b;--line:#294752;--text:#e2f0f1;--muted:#a2b9bf;--accent:#8ff0bc;--amber:#f7d68c}*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 75% 0,#163b3e,transparent 55%),var(--bg);color:var(--text);font:16px/1.6 system-ui,sans-serif;min-height:100vh}main,nav{max-width:1080px;margin:auto;padding:20px}nav{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;border-bottom:1px solid var(--line)}a{color:var(--accent);text-decoration:none;font-weight:650}nav a:hover{text-decoration:underline}h1{font-size:clamp(2rem,5vw,3.8rem);line-height:1.04;margin:18px 0;font-weight:800;letter-spacing:-.04em}p{color:var(--muted)}.eyebrow{font-size:13px;font-weight:750;color:var(--accent);letter-spacing:.12em}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:24px}.card{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:22px;min-width:0}.notice{font-size:13px;border-left:3px solid var(--amber);padding-left:12px}h2{font-size:1.2rem;margin:0 0 16px}label{display:block;color:var(--muted);font-size:14px;margin:12px 0 4px}input,textarea,button{font:inherit;width:100%;border-radius:10px;padding:12px;border:1px solid var(--line);background:#091820;color:var(--text)}textarea{resize:vertical;min-height:88px}button{cursor:pointer;background:var(--accent);color:#08241b;font-weight:750;margin-top:14px;min-height:44px}button.secondary{color:var(--text);background:transparent}button:disabled{opacity:.5;cursor:wait}button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible{outline:2px solid var(--accent);outline-offset:3px}.code{font:14px/1.6 ui-monospace,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;min-height:170px;padding:15px;background:#071219;border:1px solid var(--line);border-radius:12px;color:#b5eddd}.method{display:inline-block;padding:4px 8px;border-radius:6px;margin-right:6px;color:#08241b;background:var(--accent);font:700 12px monospace}.method.get{background:#89cdf7;color:#092636}#status{color:var(--accent);min-height:24px;overflow-wrap:anywhere;font-size:14px}.task{border-top:1px solid var(--line);padding:10px 0;overflow-wrap:anywhere}.task strong,.task small{display:block}.task small{color:var(--muted)}.row{display:flex;gap:10px}.row button{flex:1}footer{margin-top:24px;color:var(--muted);font-size:13px}@media(max-width:700px){.grid{grid-template-columns:1fr}.card{padding:16px}main,nav{padding:16px}}@media(max-width:350px){.row{display:block}}
</style></head>
<body><nav><a href="__PORTFOLIO__">← К портфолио</a><a href="/docs">Swagger UI ↗</a></nav>
<main><div class="eyebrow">PYTHON / FASTAPI / SQLITE</div><h1>Менеджер задач</h1><p>Попробуйте настоящее серверное API: добавьте задачу и получите список через HTTP-запросы. Результат ответа сервера отображается в JSON.</p><p class="notice">__NOTICE__</p>
<div class="grid"><section class="card"><h2><span class="method">POST</span>/tasks</h2><form id="form"><label for="name">Название задачи</label><input id="name" name="name" required maxlength="80" placeholder="Например, проверить API"><label for="description">Описание</label><textarea id="description" maxlength="240" placeholder="Вымышленные данные"></textarea><button type="submit">Добавить задачу</button></form>
<h2 style="margin-top:24px"><span class="method get">GET</span>/tasks</h2><div class="row"><button id="refresh" type="button" class="secondary">Получить список</button><button id="clear" type="button" class="secondary">Очистить демо</button></div><div id="status" role="status"></div><div id="tasks"></div></section>
<section class="card"><h2>Ответ сервера</h2><div id="request">GET /tasks</div><pre class="code" id="response" aria-live="polite">Загрузка…</pre><p>Откройте <a href="/docs">Swagger UI</a>, чтобы отправить запросы напрямую и изучить схему API.</p></section></div><footer>Учебная демонстрация исходного проекта · без постоянного серверного хранения.</footer>
</main><script>
const form=document.querySelector('#form'),status=document.querySelector('#status'),out=document.querySelector('#response'),list=document.querySelector('#tasks'),req=document.querySelector('#request');
function render(tasks){list.replaceChildren();if(!tasks.length){const p=document.createElement('p');p.textContent='Пока задач нет.';list.append(p)}tasks.forEach(t=>{const el=document.createElement('div');el.className='task';const title=document.createElement('strong');title.textContent='#'+t.id+' '+t.name;const desc=document.createElement('small');desc.textContent=t.description||'Без описания';el.append(title,desc);list.append(el)})}
async function call(method,url,show=true){const r=await fetch(url,{method,credentials:'same-origin',cache:'no-store'});const x=await r.json();if(show){req.textContent=method+' '+url.split('?')[0]+' · '+r.status;out.textContent=JSON.stringify(x,null,2)}if(!r.ok)throw Error(typeof x.detail==='string'?x.detail:'Проверьте введённые данные');return x}
async function update(show=true){render(await call('GET','/tasks',show))}
async function busy(action){document.querySelectorAll('button').forEach(b=>b.disabled=true);status.textContent='';try{await action()}catch(e){status.textContent='Ошибка: '+e.message}finally{document.querySelectorAll('button').forEach(b=>b.disabled=false)}}
form.addEventListener('submit',e=>{e.preventDefault();busy(async()=>{let q=new URLSearchParams({name:document.querySelector('#name').value});let desc=document.querySelector('#description').value;if(desc)q.set('description',desc);let result=await call('POST','/tasks?'+q);status.textContent='Задача №'+result.task_id+' добавлена';form.reset();await update(false)})});
document.querySelector('#refresh').addEventListener('click',()=>busy(()=>update()));
document.querySelector('#clear').addEventListener('click',()=>busy(async()=>{await call('DELETE','/demo/session');await update();status.textContent='Сеанс очищен'}));
busy(()=>update());
</script></body></html>"""
