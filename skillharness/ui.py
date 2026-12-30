"""Simple local web interface for SkillHarness (stdlib only)."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
from pathlib import Path

from .discovery import discover_skills
from .loop import AgentLoop
from .models import ModelClient
from .config import Config


HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>SkillHarness</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 20px; background: #f8f9fa; color: #111; }
  h1 { font-weight: 600; }
  label { display: block; margin: 12px 0 4px; font-size: 14px; color: #444; }
  input, textarea, select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 8px; font-size: 15px; }
  button { margin-top: 16px; background: #2563eb; color: white; border: none; padding: 12px 20px; border-radius: 8px; cursor: pointer; font-size: 15px; }
  button:hover { background: #1d4ed8; }
  #output { margin-top: 24px; background: white; border: 1px solid #e5e7eb; border-radius: 12px; padding: 16px; white-space: pre-wrap; font-family: ui-monospace, monospace; font-size: 13px; }
  .row { display: flex; gap: 12px; }
  .row > div { flex: 1; }
</style>
</head>
<body>
  <h1>SkillHarness</h1>
  <p>Simple interface for the skill-based agent harness.</p>

  <form id="form">
    <label>Goal</label>
    <textarea name="goal" rows="3" placeholder="e.g. give me a project overview">give me a project overview</textarea>

    <div class="row">
      <div>
        <label>Model</label>
        <input name="model" value="gpt-4o-mini" placeholder="gpt-4o-mini or llama3.2">
      </div>
      <div>
        <label>Base URL</label>
        <input name="base_url" value="https://api.openai.com/v1" placeholder="https://api.openai.com/v1 or http://localhost:11434/v1">
      </div>
    </div>

    <label>API Key (optional for many local models)</label>
    <input name="api_key" type="password" placeholder="sk-... or leave empty">

    <label><input type="checkbox" name="offline" style="width:auto"> Offline mode (no model call)</label>

    <button type="submit">Run</button>
  </form>

  <div id="output">Results will appear here.</div>

<script>
document.getElementById('form').onsubmit = async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  data.offline = e.target.offline.checked;
  document.getElementById('output').textContent = 'Running...';
  const res = await fetch('/run', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data) });
  const json = await res.json();
  document.getElementById('output').textContent = JSON.stringify(json, null, 2);
};
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(HTML.encode())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/run":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")

        skills = discover_skills(Path("skills"))
        offline = body.get("offline")
        model_client = None
        if not offline:
            model_client = ModelClient(
                model=body.get("model") or "gpt-4o-mini",
                api_key=body.get("api_key") or None,
                base_url=body.get("base_url") or "https://api.openai.com/v1",
            )

        loop = AgentLoop(skills, model_client=model_client)
        try:
            result = loop.run(body.get("goal") or "hello")
            self.send_response(200)
        except Exception as e:
            result = {"error": str(e)}
            self.send_response(500)

        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(result, indent=2).encode())

    def log_message(self, format, *args):
        return  # quieter


def serve(port: int = 7860):
    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"SkillHarness UI running at http://127.0.0.1:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        server.server_close()
