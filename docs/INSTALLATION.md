# Installation locale

Utiliser Git et uv 0.13.9. Ouvrir un nouveau terminal après installation de uv.
Depuis la racine de la branche DS-002, exécuter les commandes suivantes.

## Windows PowerShell

```powershell
winget install --id astral-sh.uv --exact --version 0.13.9
uv python install 3.12
uv sync --locked
uv pip check
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked pytest -q
uv run --locked streamlit run app.py --server.address=127.0.0.1
```

## Linux Bash

Avec pipx installé par le gestionnaire de paquets de la distribution, exécuter

```bash
pipx install uv==0.13.9
export PATH="$HOME/.local/bin:$PATH"
uv python install 3.12
uv sync --locked
uv pip check
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked pytest -q
uv run --locked streamlit run app.py --server.address=127.0.0.1
```

## Contrôle

Ouvrir http://127.0.0.1:8501 et vérifier les quatre compteurs puis Exploration.
Arrêter avec Ctrl+C. Si le port est occupé, ajouter --server.port=8502 et adapter
l’adresse. uv gère .venv automatiquement. En cas de verrou incohérent, vérifier
la branche et restaurer la paire pyproject.toml et uv.lock de la même version.

Au premier affichage, local/ reçoit catalog.sqlite3 et les dossiers datasets,
models, experiments et reports. Pour déplacer le stockage, définir DATALAB_HOME
vers un dossier privé accessible en écriture hors du dépôt avant le lancement.
Sauvegarder ce dossier application arrêtée. Les tests utilisent des répertoires
temporaires isolés. Ne jamais ajouter de données ou de secrets à Git.
