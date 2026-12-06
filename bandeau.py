"""Bandeau Token pour Codex (appli de bureau ET ligne de commande).
Lit le dernier événement token_count des journaux ~/.codex/sessions (chiffres exacts de l'API).
Clic gauche + glisser = déplacer. Clic droit = quitter."""
import glob
import json
import os
import tkinter as tk

SESSIONS = os.path.join(os.path.expanduser("~"), ".codex", "sessions")
QUEUE = 262144  # lecture de la fin du fichier seulement


def dernier_journal():
    fichiers = glob.glob(os.path.join(SESSIONS, "**", "rollout-*.jsonl"), recursive=True)
    return max(fichiers, key=os.path.getmtime) if fichiers else None


def dernier_compte(chemin):
    """Renvoie (info, limites) du dernier token_count, ou (None, None)."""
    with open(chemin, "rb") as f:
        f.seek(0, os.SEEK_END)
        f.seek(max(0, f.tell() - QUEUE))
        lignes = f.read().decode("utf-8", "ignore").splitlines()
    for ligne in reversed(lignes):
        if '"token_count"' not in ligne:
            continue
        try:
            p = json.loads(ligne)["payload"]
        except (ValueError, KeyError):
            continue  # première ligne coupée par la lecture de la fin
        if p.get("type") == "token_count" and p.get("info"):
            return p["info"], p.get("rate_limits") or {}
    return None, None


def couleur(pct):
    return "#ff5555" if pct >= 90 else "#ffaa33" if pct >= 70 else "#4cc38a"


def lire():
    """(utilisé, fenêtre, % du mois ou None, fenêtre de mois en jours) ou None."""
    j = dernier_journal()
    if not j:
        return None
    info, lim = dernier_compte(j)
    if not info:
        return None
    utilise = info["last_token_usage"]["input_tokens"]
    fenetre = info.get("model_context_window") or 0
    prim = (lim or {}).get("primary") or {}
    return utilise, fenetre, prim.get("used_percent"), info["total_token_usage"]["total_tokens"]


class Bandeau:
    def __init__(self):
        self.r = tk.Tk()
        r = self.r
        r.overrideredirect(True)
        r.attributes("-topmost", True)
        r.attributes("-alpha", 0.93)
        r.configure(bg="#14161b")
        r.geometry("+%d+10" % (r.winfo_screenwidth() - 340))
        self.titre = tk.Label(r, text="Codex", fg="#9aa4b2", bg="#14161b", font=("Segoe UI", 9, "bold"))
        self.titre.pack(anchor="w", padx=10, pady=(6, 0))
        self.l1 = tk.Label(r, fg="#e8ecf1", bg="#14161b", font=("Segoe UI", 10), width=36, anchor="w")
        self.l1.pack(padx=10)
        self.barre = tk.Canvas(r, width=300, height=8, bg="#2a2e37", highlightthickness=0)
        self.barre.pack(padx=10, pady=2)
        self.l2 = tk.Label(r, fg="#e8ecf1", bg="#14161b", font=("Segoe UI", 10), width=36, anchor="w")
        self.l2.pack(padx=10, pady=(0, 6))
        for w in (r, self.titre, self.l1, self.l2, self.barre):
            w.bind("<ButtonPress-1>", self.debut)
            w.bind("<B1-Motion>", self.deplace)
            w.bind("<Button-3>", lambda e: r.destroy())
        self.maj()

    def debut(self, e):
        self.dx, self.dy = e.x_root - self.r.winfo_x(), e.y_root - self.r.winfo_y()

    def deplace(self, e):
        self.r.geometry("+%d+%d" % (e.x_root - self.dx, e.y_root - self.dy))

    def maj(self):
        try:
            d = lire()
        except OSError:
            d = None
        self.barre.delete("all")
        if not d:
            self.l1.config(text="En attente d'une session Codex…")
            self.l2.config(text="")
        else:
            utilise, fenetre, mois, total = d
            pct = utilise * 100 / fenetre if fenetre else 0
            self.l1.config(text="Fenêtre : %s / %s  (%.0f %%)" % (f"{utilise:,}".replace(",", " "), f"{fenetre:,}".replace(",", " "), pct), fg=couleur(pct))
            self.barre.create_rectangle(0, 0, 300 * min(pct, 100) / 100, 8, fill=couleur(pct), width=0)
            txt = "Session : %s tokens" % f"{total:,}".replace(",", " ")
            if mois is not None:
                txt += "   |   Mois : %.0f %%" % mois
            self.l2.config(text=txt, fg=couleur(mois) if mois is not None else "#e8ecf1")
        self.r.after(2000, self.maj)


if __name__ == "__main__":
    Bandeau().r.mainloop()
