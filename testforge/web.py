"""One-page web UI (stdlib http.server). Run: python3 -m testforge.web"""
from __future__ import annotations

import ast
import json
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .generator import generate
from .runner import run_all
from .scoring import select

PAGE = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>TestForge</title><style>
body{font-family:system-ui;max-width:860px;margin:2rem auto;padding:0 1rem}
textarea{width:100%;height:220px;font-family:monospace}
button{padding:.6rem 1.4rem;font-size:1rem;cursor:pointer}
li{margin:.3rem 0;font-family:monospace;font-size:.9rem}
</style></head><body>
<h1>🔨 TestForge</h1>
<p>Tempel modul Python. TestForge menulis kandidat test dari spec di
docstring + batas numerik, menjalankannya di sandbox, dan hanya
menampilkan yang bermakna: 🔴 menangkap bug, 🟢 lulus, ⚠️ error.</p>
<textarea id="src" placeholder="def apply_discount(total): ..."></textarea>
<p><button onclick="run()">Forge tests</button></p>
<ul id="out"></ul>
<script>
async function run(){
  const out=document.getElementById('out');out.innerHTML='<li>menjalankan…</li>';
  const r=await fetch('/run',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({source:document.getElementById('src').value})});
  const data=await r.json();out.innerHTML='';
  const icon={'lulus':'🟢','gagal-menangkap-bug':'🔴','error':'⚠️'};
  for(const row of data.results){
    const li=document.createElement('li');
    li.textContent=`${icon[row.status]} [${row.status}] ${row.function}::${row.name} (${row.origin}, skor ${row.score}) — ${row.detail}`;
    out.appendChild(li);}
  if(!data.results.length)out.innerHTML='<li>Tidak ada kandidat — tambahkan Example: di docstring.</li>';
}
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._send(200, PAGE.encode(), "text/html; charset=utf-8")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        source = json.loads(self.rfile.read(length) or b"{}").get("source", "")
        results = []
        try:
            functions = [
                n.name for n in ast.walk(ast.parse(source))
                if isinstance(n, ast.FunctionDef)
            ]
        except SyntaxError as e:
            functions = []
            results.append({"function": "-", "name": "parse", "origin": "-",
                            "status": "error", "detail": str(e)})
        with tempfile.TemporaryDirectory() as tmp:
            module = Path(tmp, "target_module.py")
            module.write_text(source)
            raw = []
            for fn in functions:
                raw.extend(run_all(module, generate(source, fn)))
            kept, stats = select(raw)
            for s in kept:
                r = s.result
                results.append({"function": r.candidate.name.split("__")[0],
                                "name": r.candidate.name,
                                "origin": r.candidate.origin,
                                "status": r.status, "score": s.score,
                                "detail": r.detail})
        self._send(200, json.dumps({"results": results}).encode(), "application/json")

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("TestForge UI di http://127.0.0.1:8765")
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
