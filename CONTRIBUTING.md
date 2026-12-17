# Workflow Git – Collector.shop

## 1. Organisation de l'équipe

| Rôle | Responsabilités | Membre(s) |
|---|---|---|
| Développeur·se | Crée ses branches `feature/*`, ouvre les PR vers `dev` | Toute l'équipe |
| Relecteur·rice | Relit et approuve les PR (1 approbation minimum) | emi-rou |
| Responsable des releases | Ouvre la PR `dev` → `main`, lance `cz bump`, tague la version | JOJOK63 |

Règles :
- Un seul dépôt commun, et tous les membres y sont ajoutés comme collaborateurs.
- `main` et `dev` sont **protégées** : aucun push direct, tout passe par une PR relue.
- Celui qui écrit une PR ne l'approuve pas lui-même.
- Chaque tâche correspond à un ticket Jira, et chaque ticket à une branche.

## 2. Branches (Git Flow simplifié)

```
main      ●───────────────●────────── (production, tags v0.1.0, v0.2.0…)
           \             /
dev         ●──●────●───●──────────── (intégration)
                \  /  \/
feature/xxx      ●●    ●●            (une branche par fonctionnalité)
```

| Branche | Rôle | Créée depuis | Fusionnée dans |
|---|---|---|---|
| `main` | Production, stable, versionnée | — | — |
| `dev` | Intégration | `main` | `main` (release) |
| `feature/<nom>` | Une fonctionnalité ou une correction | `dev` | `dev` via PR |
| `release/<x.y.z>` | Préparation d'une version | `dev` | `main` via PR |
| `hotfix/<nom>` *(optionnel)* | Correctif urgent en prod | `main` | `main` + `dev` |

### Développer une fonctionnalité, étape par étape

À refaire pour **chaque** ticket, même une petite correction de documentation.

**1. Prendre le ticket dans Jira**

Assignez-vous le ticket et passez-le en **En cours**. Notez sa clé (par exemple `COL-12`).

**2. Créer la branche depuis `dev` à jour**

```bash
cd <dossier-du-depot>/Cube3
git switch dev
git pull
git switch -c feature/COL-12-alerte-prix
```

Nom de branche : `feature/<clé-jira>-<description-courte>`, en minuscules, avec des tirets.

**3. Coder et tester en local**

Faites les modifications, puis vérifiez avant de commiter :

```bash
uv run ruff check .      # lint et règles de sécurité
uv run black .           # formatage
uv run pytest            # tests
```

Pour un fichier Markdown, ouvrez l'aperçu avec `Ctrl+Shift+V` dans VS Code pour vérifier le rendu.

**4. Commiter**

```bash
git add <fichiers modifiés>
uv run cz commit         # assistant guidé, ou :
git commit -m "feat(catalogue): ajouter l'historique des prix (COL-12)"
```

Les hooks pre-commit se lancent tout seuls. S'ils refusent le commit (format, message non conforme…), corrigez, refaites `git add`, puis recommitez. Plusieurs petits commits valent mieux qu'un gros.

**5. Pousser la branche**

```bash
git push -u origin feature/COL-12-alerte-prix
```

**6. Ouvrir la pull request vers `dev`**

Sur GitHub : *New pull request*, `base: dev` ← `compare: feature/COL-12-alerte-prix`.
- Titre au format Conventional Commits, avec la clé Jira : `feat(catalogue): ajouter l'historique des prix (COL-12)`.
- Description : ce qui change, pourquoi, comment le tester.
- Assignez un relecteur.

**7. Relecture et CI**

- Attendez que la CI soit verte. Si elle échoue, corrigez sur la même branche, commitez et poussez : la PR se met à jour toute seule.
- Le relecteur commente ou approuve. Répondez aux commentaires, corrigez de la même façon, puis marquez les conversations comme résolues.

**8. Fusionner**

Une fois la PR approuvée et la CI verte, cliquez sur **Merge pull request**.

**9. Nettoyer en local**

```bash
git switch dev
git pull
git branch -d feature/COL-12-alerte-prix
git fetch --prune
```

**10. Fermer le ticket Jira**

Passez le ticket en **Terminé**, après avoir vérifié la Definition of Done (section 6).

## 3. Commits standardisés (Conventional Commits)

Format : `type(scope): description`

| Type | Usage | Effet sur la version |
|---|---|---|
| `feat` | Nouvelle fonctionnalité | MINOR |
| `fix` | Correction de bug | PATCH |
| `docs` | Documentation | — |
| `style` | Formatage, sans changement de logique | — |
| `refactor` | Restructuration du code | — |
| `test` | Ajout ou modification de tests | — |
| `chore` | Maintenance, dépendances | — |
| `ci` | Pipeline CI/CD | — |

Changement cassant (MAJOR) : `feat!: ...` ou footer `BREAKING CHANGE: ...`

Exemples :
```
feat(panier): ajouter un article au panier
fix(auth): corriger l'expiration du token
feat(api)!: renommer /items en /articles

BREAKING CHANGE: l'endpoint /items est supprimé
```

## 4. Release

1. Partir de `dev` à jour :
   ```bash
   git switch dev && git pull
   git switch -c release/x.y.z
   ```
2. Calculer et appliquer la version :
   ```bash
   uv run cz bump --dry-run    # vérifier la version proposée
   uv run cz bump              # version, CHANGELOG.md, commit et tag vX.Y.Z, en une commande
   git push -u origin release/x.y.z
   ```
3. PR `release/x.y.z → main`, mergée en **Create a merge commit** (pas de squash : le tag doit rester dans l'historique de `main`).
4. Après le merge : `git push origin vX.Y.Z` → le workflow `release.yml` crée la release GitHub.
5. Synchroniser `main` vers `dev` :
   - sur GitHub, *New pull request* avec `base: dev` ← `compare: main`, titre `chore: report de la release X.Y.Z dans dev` ;
   - CI verte, approbation, fusion en **Create a merge commit** ;
   - en local : `git switch dev && git pull`, puis `git branch -d release/x.y.z` et `git fetch --prune`.

   Sans cette étape, `dev` reste sur l'ancienne version : la release suivante partirait d'un `pyproject.toml` et d'un `CHANGELOG.md` dépassés.

## 5. Hotfix

Correction urgente d'un bug présent sur `main` :

1. `git switch main && git pull`, puis `git switch -c hotfix/description`.
2. Corriger avec un commit `fix: …`, puis `uv run cz bump` (version de correctif).
3. PR `hotfix/… → main` (merge commit), puis `git push origin vX.Y.Z`.
4. Synchroniser `main` vers `dev`, comme à l'étape 5 de la Release.

## 6. Definition of Done

Une tâche est terminée quand :

- [ ] le code respecte Ruff et Black (hooks pre-commit et CI verts) ;
- [ ] les fonctions publiques ont une docstring ;
- [ ] des tests couvrent le nouveau code (couverture ≥ 80 % dès qu'elle sera exigée) ;
- [ ] les messages de commit et le titre de la PR respectent Conventional Commits ;
- [ ] la PR est relue, approuvée et ses conversations sont résolues ;
- [ ] la documentation (README, CONTRIBUTING) est à jour si besoin ;
- [ ] aucun secret dans le code ni dans la configuration (gitleaks vert) ;
- [ ] l'issue liée est fermée (`Closes #N`) et le ticket Jira est en Terminé.

## 7. Secrets

Aucun secret (mot de passe, jeton d'API, clé privée, chaîne de connexion) ne doit être commité.

- Les secrets de la CI vont dans **Settings → Secrets and variables → Actions** ; en local, dans un fichier `.env` ignoré par Git.
- **gitleaks** bloque tout commit contenant un secret (hook pre-commit) et fait échouer la CI s'il en trouve un.
- Faux positif (donnée de test) : ajouter `# gitleaks:allow` en fin de ligne, ou une exception dans `.gitleaks.toml`.
- Secret commité par erreur : le **révoquer et le changer immédiatement**, puis prévenir l'équipe. Le retirer du code ne suffit pas : le dépôt est public et l'historique reste lisible.

Analyse complète de l'historique (gitleaks installé sur le poste) :

```bash
gitleaks git -v
```

## 8. Installation sur chaque poste (une fois)

Prérequis : [uv](https://docs.astral.sh/uv/) et Git.

```bash
uv sync                      # installe Python 3.13, commitizen, pre-commit…
uv run pre-commit install --hook-type pre-commit --hook-type commit-msg --hook-type pre-push
```

Les hooks vérifient ensuite automatiquement :
- **commit-msg** : un message non conforme est refusé ;
- **pre-push** : une branche qui contient un commit non conforme n'est pas poussée ;
- **pre-commit** : les espaces, fichiers YAML et marqueurs de conflit, et aucun commit direct sur `main` ou `dev`.

Pour écrire un commit de manière guidée : `uv run cz commit`.

## 9. Protection des branches (admin, une fois)

```bash
./scripts/protect-branches.sh <owner>/<repo>
```

Ou à la main : *Settings → Branches → Add rule* sur `main` et `dev` : *Require a pull request*, 1 approbation, *Require review from Code Owners*, sans force push ni suppression.
