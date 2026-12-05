import json, subprocess, sys
p = subprocess.Popen([sys.executable, "-u", "barre.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
def rq(i, m, params=None):
    p.stdin.write((json.dumps({"jsonrpc": "2.0", "id": i, "method": m, "params": params or {}}) + "\n").encode()); p.stdin.flush()
    return json.loads(p.stdout.readline())
assert "result" in rq(1, "initialize")
assert rq(2, "tools/list")["result"]["tools"][0]["_meta"]["openai/ui"]["entrypoints"][0]["type"] == "statusline"
etat = {"thread": {"model": {"display_name": "GPT-6-Luna", "reasoning_level": "medium"}, "workspace": {"cwd": "C:\Dossier"},
  "usage": {"context": {"used_percentage": 9, "used_tokens": 27800, "context_window_size": 258400}, "total": {"total_input_tokens": 341000, "output_tokens": 2650}, "cost": {"total_cost_usd": 0.12}}},
  "account": {"rate_limits": [{"primary_limit": {"used_percent": 61, "window_minutes": 300, "resets_at": None}, "secondary_limit": {"used_percent": 20, "window_minutes": 10080, "resets_at": None}}]}}
r = rq(3, "resources/read", {"uri": "ui://barre-jerome/footer", "_meta": {"com.openai/codex-statusline-state": etat}})
arbre = json.loads(r["result"]["contents"][0]["text"]); print(json.dumps(arbre, ensure_ascii=False)[:700])
assert rq(4, "resources/read", {"uri": "ui://barre-jerome/footer"})["result"]  # état vide accepté
p.kill(); print("OK")
