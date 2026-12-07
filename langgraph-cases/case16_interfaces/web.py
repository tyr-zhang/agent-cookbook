"""案例16（Web，LangGraph 版）：标准库 http.server 聊天页。同一 Agent 套不同壳子。"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))

from agent import reply

HOST, PORT = "127.0.0.1", 8766
SESSION_ID = "web_demo_user"

PAGE = """<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><title>案例16：LangGraph 聊天</title>
<style>body{font-family:-apple-system,sans-serif;max-width:640px;margin:40px auto;padding:0 16px}
#log{border:1px solid #ddd;border-radius:8px;padding:12px;height:360px;overflow-y:auto;margin-bottom:12px}
.msg{margin:6px 0}.user{color:#0a58ca}.bot{color:#198754}
form{display:flex;gap:8px}input{flex:1;padding:8px}button{padding:8px 16px}</style></head><body>
<h2>案例16：LangGraph Agent 聊天网页</h2><div id="log"></div>
<form id="form"><input id="input" placeholder="说点什么……" autocomplete="off"><button>发送</button></form>
<script>const log=document.getElementById('log'),form=document.getElementById('form'),input=document.getElementById('input');
function append(role,text){const div=document.createElement('div');div.className='msg '+role;
div.textContent=(role==='user'?'你: ':'助手: ')+text;log.appendChild(div);log.scrollTop=log.scrollHeight}
form.addEventListener('submit',async e=>{e.preventDefault();const text=input.value.trim();if(!text)return;
append('user',text);input.value='';const resp=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text})});
append('bot',(await resp.json()).reply)})</script></body></html>"""


class ChatHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if urlparse(self.path).path == "/":
            self._send(200, PAGE.encode(), "text/html; charset=utf-8")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if urlparse(self.path).path != "/api/chat":
            self._send(404, b"not found", "text/plain")
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            message = str(json.loads(self.rfile.read(length)).get("message", "")).strip()
        except json.JSONDecodeError:
            message = ""
        if not message:
            self._send(400, b'{"error":"empty"}', "application/json")
            return
        self._send(200, json.dumps({"reply": reply(SESSION_ID, message)}, ensure_ascii=False).encode(), "application/json")

    def _send(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    server = ThreadingHTTPServer((HOST, PORT), ChatHandler)
    print(f"打开 http://{HOST}:{PORT} 聊天（Ctrl+C 停止）")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
