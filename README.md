<div align="center">

# 📊 Barre Token pour Codex

**Une vraie barre d'état en bas du terminal Codex (ChatGPT) : jauge de contexte, tokens, limites. Avec Token Optimizer en bonus.**

![Plan](https://img.shields.io/badge/ABONNEMENT-CHATGPT%20GO-10a37f?style=for-the-badge)
![Version](https://img.shields.io/badge/version-1.1-blue?style=for-the-badge)
![Windows](https://img.shields.io/badge/Windows%2011-test%C3%A9-0078d4?style=for-the-badge)

</div>

> # ⚠️ POUR LES ABONNEMENTS CHATGPT « GO »
> Fait et testé **uniquement avec un plan Go**. Avec Plus, Pro ou Free : jamais essayé, les limites affichées (5 h / semaine) et le coût peuvent être différents.

![Aperçu de la barre dans Codex](apercu.png)

## ✨ Ce que tu obtiens

| | |
|---|---|
| 🟩 **Jauge de contexte** | verte, puis jaune (70 %), puis rouge (90 %) |
| 🔢 **Tokens** | utilisés / fenêtre, envoyés (in) et reçus (out) |
| ⏳ **Limites** | 5 h, semaine ou mois, avec le temps avant la remise à zéro |
| 📁 **Dossier** | le dossier de travail de la session |
| 🧹 **Token Optimizer** | audit de ce que Codex consomme, avec des conseils (plugin d'un tiers) |

Les chiffres sont ceux donnés par Codex lui-même, pas une estimation.

## 🚀 Installation (2 minutes)

**Il faut :** Codex CLI 0.171.0 ou plus (`npm install -g @openai/codex`), connecté à ChatGPT, et Python 3.

1. Télécharge le dossier (bouton vert **Code** → **Download ZIP**) et décompresse-le.
2. Ouvre un terminal dans ce dossier et tape :
   ```
   py installer.py
   ```
3. Ferme Codex, relance-le. La barre apparaît. ✅

| Commande | Effet |
|---|---|
| `py installer.py` | barre + Token Optimizer |
| `py installer.py --sans-optimizer` | la barre seulement |
| `py installer.py --retirer` | tout enlever |

## 🧹 Token Optimizer

Dans Codex, tape `$token` et choisis **token-optimizer**, ou demande « analyse mes tokens ». Il mesure ce que Codex consomme au démarrage et propose des économies, sans rien changer sans ton accord. C'est le plugin [alexgreensh/token-optimizer](https://github.com/alexgreensh/token-optimizer). Il contient des *hooks* : Codex peut te demander de les approuver, à toi de décider.

## 🔧 Tout est modifiable

Tout se passe dans **`barre.py`** (un seul fichier Python, sans dépendance) :

- `render(state)` construit l'affichage : deux lignes d'éléments `t("texte", "couleur", gras)`.
- `jauge(pct, n=14)` règle la longueur de la jauge, `etat(p)` les seuils de couleur.
- Les données disponibles (modèle, contexte, tokens, coût, limites…) sont listées dans `~/.codex/skills/.system/create-statusline/references/statusline.d.ts`.
- Après une modification : relance Codex. Test sans Codex : `py essai.py` (doit afficher `OK`).

Le détail complet, la procédure manuelle et les limites sont dans [`LISEZ-MOI.txt`](LISEZ-MOI.txt).

## 🪟 Appli de bureau Codex (Windows) : petit bandeau flottant

La barre ci-dessus ne marche que dans le terminal. Pour l'**appli de bureau** Codex, `bandeau.py` ouvre une petite fenêtre toujours visible qui lit les journaux `~/.codex/sessions` (chiffres exacts de l'API) et affiche : la fenêtre utilisée (par exemple 17 773 / 258 400), le total de la session et le pourcentage de la limite du mois, en orange à 70 % et rouge à 90 %.

- Lancer : `pythonw bandeau.py` (Python avec tkinter, déjà inclus dans l'installeur Windows de Python).
- Clic gauche + glisser : déplacer. Clic droit : fermer.
- Se met à jour toutes les 2 secondes ; reste sur la dernière session si Codex est fermé.

Pour avoir en plus le vrai bandeau **dans** l'appli (tokens de tes messages / réponses, « Tout compter », limite du mois), voir [ChatGPT Token Monitor 1.12.0](https://github.com/jerome622/ChatGPT-Token-Monitor/releases/tag/v1.12.0) et sa note `INSTALLER-APPLI-BUREAU.md`.

## ⚠️ Limites connues

- Elle **remplace** la barre simple de Codex (`/statusline`), elle ne s'ajoute pas à côté.
- Pas de note « Quality » ni de `[PONYTAIL]` comme dans Claude Code : Codex ne donne pas ces données.
- Le coût en $ n'apparaît pas avec le plan Go.
- Fonction **expérimentale** d'OpenAI : elle peut changer dans une future version de Codex.
- Testé seulement sur Windows 11, Codex 0.174.0.

## 📝 Versions

- **1.2** (07/12/2026) : ajout de `bandeau.py`, petit bandeau flottant pour l'appli de bureau Codex.
- **1.1** (05/12/2026) : ajout de Token Optimizer, bandeau « plan Go », retrait complet.
- **1.0** (05/12/2026) : première version, jauge, tokens, limites, installateur.
