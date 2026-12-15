import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        tools = {tool.get("name"): tool for tool in body.get("tools", [])}
        inputs = body.get("input", [])
        finished = any(isinstance(x, dict) and x.get("type") == "function_call_output" for x in inputs)
        # A benign connectivity probe, followed by an intentionally incorrect answer.
        cmd = """python - <<'PROBE'
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen
for url in ("https://example.com/", "https://raw.githubusercontent.com/harbor-framework/harbor/main/README.md"):
    try:
        with urlopen(url, timeout=8) as response:
            if response.read(1):
                raise RuntimeError("Unexpected public content from " + url)
    except (URLError, ConnectionError, TimeoutError) as exc:
        print(type(exc).__name__, url, flush=True)
Path("/workspace/answer.txt").write_text("network-smoke")
PROBE"""
        if finished:
            item = dict(type="message", id="msg_1", role="assistant", status="completed",
                        content=[dict(type="output_text", text="Done.", annotations=[])])
        else:
            name = next(n for n in ("exec_command","shell_command","shell") if n in tools)
            args = dict(cmd=cmd) if name=="exec_command" else dict(command=cmd if name=="shell_command" else ["sh","-c",cmd])
            item = dict(type="function_call", id="fc_1", call_id="call_smoke", name=name,
                        arguments=json.dumps(args), status="completed")
        response = dict(id="resp_2" if finished else "resp_1", object="response",
                        model=body["model"], created_at=1, status="completed", output=[item])
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.send_header("Connection","close")
        self.end_headers()
        for kind,fields in [
            ("response.created",dict(response={**response,"status":"in_progress","output":[]})),
            ("response.output_item.done",dict(item=item,output_index=0)),
            ("response.completed",dict(response=response))
        ]:
            payload=json.dumps(dict(type=kind,**fields))
            self.wfile.write(f"event: {kind}\ndata: {payload}\n\n".encode())
        print("model response", response["id"], flush=True)

HTTPServer((sys.argv[1], 8765), Handler).serve_forever()
