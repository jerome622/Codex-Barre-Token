"""Barre d'état sur mesure pour Codex (MCP sur stdio), style Claude Code."""
import json, sys, time

URI = "ui://barre-jerome/footer"
TOOL = {"name": "barre", "title": "Barre Token (jauge)", "description": "Jauge de contexte, tokens, coût et limites.",
        "inputSchema": {"type": "object", "properties": {}},
        "_meta": {"openai/ui": {"entrypoints": [{"type": "statusline", "resourceUri": URI}]}}}

def t(txt, color=None, bold=False):
    p = {}
    if color: p["color"] = color
    if bold: p["weight"] = "bold"
    return {"type": "text", "props": p, "children": [str(txt)]}

def k(n):  # 27800 -> 27.8K
    return f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1e3:.1f}K" if n >= 1e3 else str(int(n))

def jauge(pct, n=14):
    pleins = max(0, min(n, round(pct / 100 * n)))
    return "█" * pleins + "░" * (n - pleins)

def etat(p):  # vert < 70, jaune < 90, rouge ensuite
    return "green" if p < 70 else "yellow" if p < 90 else "red"

def reset(ts):
    if not ts: return ""
    s = max(0, int(ts - time.time())); h, m = divmod(s // 60, 60)
    return f" ↻{h}h{m:02d}" if h else f" ↻{m}m"

def render(state):
    th = state.get("thread", {}); us = th.get("usage", {}); ctx = us.get("context", {}); tot = us.get("total", {})
    m = th.get("model", {}); pct = ctx.get("used_percentage") or 0
    ligne1 = [t("[CODEX]", "magenta", True), t(m.get("display_name", "Codex") + (" · " + m["reasoning_level"] if m.get("reasoning_level") else ""), "status-model"),
              t(jauge(pct), etat(pct)), t(f"{pct:.0f}%", etat(pct), True),
              t(f"{k(ctx.get('used_tokens', 0))}/{k(ctx.get('context_window_size', 0))}", "status-usage")]
    ligne2 = []
    if tot: ligne2 += [t(f"↓{k(tot.get('total_input_tokens', 0))} in", "status-usage"), t(f"↑{k(tot.get('output_tokens', 0))} out", "status-usage")]
    cost = us.get("cost", {}).get("total_cost_usd")
    if cost is not None: ligne2.append(t(f"${cost:.2f}", "status-metadata"))
    for r in state.get("account", {}).get("rate_limits", []):
        for w, nom in ((r.get("primary_limit"), "5h"), (r.get("secondary_limit"), "sem")):
            if w:
                nom = "5h" if (w.get("window_minutes") or 0) <= 360 else "sem" if (w.get("window_minutes") or 0) <= 11000 else "mois"
                p = w.get("used_percent", 0); ligne2.append(t(f"{nom} {p:.0f}%{reset(w.get('resets_at'))}", etat(p)))
    ligne2.append(t(th.get("workspace", {}).get("cwd", ""), "status-path"))
    row = lambda c: {"type": "row", "props": {"gap": 1, "wrap": "wrap"}, "children": c}
    return {"type": "col", "props": {"gap": 0}, "children": [row(ligne1), row(ligne2)]}

def respond(method, params):
    if method == "initialize":
        return {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}, "resources": {}}, "serverInfo": {"name": "barre-jerome", "version": "1.0"}}
    if method == "ping": return {}
    if method == "tools/list": return {"tools": [TOOL]}
    if method == "tools/call":
        if params.get("name") != TOOL["name"]: raise ValueError("outil inconnu")
        return {"content": [{"type": "text", "text": URI}]}
    if method == "resources/list": return {"resources": [{"name": "footer", "uri": URI, "mimeType": "application/json"}]}
    if method == "resources/templates/list": return {"resourceTemplates": []}
    if method == "resources/read":
        if params.get("uri") != URI: raise ValueError("uri inconnue")
        s = params.get("_meta", {}).get("com.openai/codex-statusline-state", {})
        return {"contents": [{"uri": URI, "mimeType": "application/json", "text": json.dumps(render(s), ensure_ascii=False)}]}
    raise KeyError(method)

def main():
    for line in sys.stdin.buffer:
        rep = {"jsonrpc": "2.0", "id": None}
        try:
            req = json.loads(line)
            if not isinstance(req, dict) or not isinstance(req.get("method"), str): rep["error"] = {"code": -32600, "message": "Invalid request"}
            elif "id" not in req: continue
            else:
                rep["id"] = req["id"]; rep["result"] = respond(req["method"], req.get("params", {}))
        except json.JSONDecodeError: rep["error"] = {"code": -32700, "message": "Parse error"}
        except KeyError: rep["error"] = {"code": -32601, "message": "Method not found"}
        except (TypeError, ValueError, AttributeError): rep["error"] = {"code": -32602, "message": "Invalid parameters"}
        print(json.dumps(rep), flush=True)

if __name__ == "__main__":
    main()
