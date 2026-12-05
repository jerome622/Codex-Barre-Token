"""POUR LES PLANS CHATGPT GO.
Installe la barre Codex + Token Optimizer : py installer.py
  sans Token Optimizer : py installer.py --sans-optimizer   |   tout retirer : py installer.py --retirer"""
import re, shutil, subprocess, sys
from pathlib import Path

CODEX = Path.home() / ".codex"
DEST = CODEX / "statusline"
PROVIDER = 'status_line_provider = { server = "barre-jerome", tool = "barre" }'

def codex(*args):
    # shortcut: "codex" doit être dans le PATH ; sinon lancer depuis un terminal où `codex --version` marche
    r = subprocess.run(["codex", *args], capture_output=True, text=True, shell=(sys.platform == "win32"))
    print(" ".join(["codex", *args]), "->", (r.stdout + r.stderr).strip().splitlines()[-1:] or "ok")
    return r.returncode == 0

def retirer():
    codex("mcp", "remove", "barre-jerome")
    codex("plugin", "remove", "token-optimizer@alexgreensh-token-optimizer")
    cfg = CODEX / "config.toml"
    if cfg.exists():
        cfg.write_text(re.sub(r"^status_line_provider = .*\n", "", cfg.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8", newline="\n")
    print("Retiré. Relance Codex.")

def installer():
    print("=== BARRE CODEX — POUR LES PLANS CHATGPT GO ===")
    DEST.mkdir(parents=True, exist_ok=True)
    shutil.copy(Path(__file__).with_name("barre.py"), DEST / "barre.py")
    ok = codex("mcp", "add", "barre-jerome", "--", sys.executable, "-u", str(DEST / "barre.py"))
    ok &= codex("features", "enable", "tui_extensions_statusline")
    cfg = CODEX / "config.toml"
    t = cfg.read_text(encoding="utf-8") if cfg.exists() else ""
    if "status_line_provider" not in t:
        shutil.copy(cfg, cfg.with_name("config.toml.avant-barre")) if cfg.exists() else None
        t = t.replace("[tui]\n", "[tui]\n" + PROVIDER + "\n", 1) if "[tui]" in t else "[tui]\n" + PROVIDER + "\n\n" + t
        cfg.write_text(t, encoding="utf-8", newline="\n")
    if "--sans-optimizer" not in sys.argv:   # plugin tiers (alexgreensh/token-optimizer) : audit des tokens, skill $token-optimizer
        codex("plugin", "marketplace", "add", "alexgreensh/token-optimizer")
        ok &= codex("plugin", "add", "token-optimizer@alexgreensh-token-optimizer")
    print("Terminé." if ok else "Terminé avec des erreurs : voir LISEZ-MOI.txt, section « À la main ».", "Ferme Codex et relance-le.")

if __name__ == "__main__":
    retirer() if "--retirer" in sys.argv else installer()
