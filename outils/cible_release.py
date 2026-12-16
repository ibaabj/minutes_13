#!/usr/bin/env python3
"""Minutes 13 — commit cible d'une pré-version GitHub créée par le jeton de GitHub Actions.

Le jeton GITHUB_TOKEN ne peut pas créer une étiquette sur un commit qui modifie .github/workflows
(HTTP 403 « Resource not accessible by integration ») : on remonte l'historique jusqu'au premier commit
simple (un seul parent) qui ne touche aucun fichier de .github/. Affiche son SHA.
"""
import subprocess

def git(*a):
    return subprocess.run(['git', *a], capture_output=True, text=True, check=True).stdout

for sha in git('log', '--format=%H %P', '-n', '200').splitlines():
    c, *parents = sha.split()
    if len(parents) != 1:
        continue
    fichiers = git('diff-tree', '--no-commit-id', '--name-only', '-r', c).split()
    if not any(f.startswith('.github/') for f in fichiers):
        print(c)
        break
