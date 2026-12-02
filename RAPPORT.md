# Rapport de TP – CI/CD M1

Compte GitHub : @itsaam

Dépôt : https://github.com/itsaam/vincitasks

## Jour 1 – Contrôle des changements et premier pipeline
### TP 1A · Dépôt et règles de contribution

Le [ruleset Protect main](https://github.com/itsaam/vincitasks/rules/28384939) est actif sur la branche par défaut.

| Règle | Justification |
| --- | --- |
| Suppression interdite | Empêche la suppression accidentelle de la branche principale. |
| Push forcé interdit | Protège l’historique partagé contre les réécritures. |
| Pull request obligatoire | Bloque les modifications directes et permet de discuter du changement avant la fusion. |
| Révocation des approbations après un nouveau commit | Évite qu’une ancienne approbation s’applique à du code modifié depuis la revue. |
| Conversations à résoudre avant fusion | Évite de fusionner une modification qui laisse une remarque de revue sans réponse. |
| Liste de contournement vide | Applique les règles à tous les comptes, y compris au propriétaire du dépôt. |

Le TP a été réalisé en solo. GitHub empêche l’auteur d’approuver sa propre PR, donc le nombre d’approbations obligatoires est de zéro et l’approbation du propriétaire de code n’est pas exigée. La [PR de contribution](https://github.com/itsaam/vincitasks/pull/1) installe `CODEOWNERS` et le modèle de PR.

Le test de push direct a renvoyé `GH013`. Le commit d’essai a été retiré de la branche locale après la capture.

![Capture du terminal montrant le refus du push direct sur main](preuves/push-direct-refuse.png)

La [PR sur la priorité des tâches](https://github.com/itsaam/vincitasks/pull/2) a été relue localement, puis approuvée avec un commentaire sur GitHub avant sa fusion. Les 6 tests initiaux puis les 8 tests après ajout de la priorité ont réussi sous Python 3.12, ainsi que Ruff. L’API a aussi été vérifiée en HTTP avec une base SQLite existante et redémarrée.

### TP 1B · Premier pipeline CI

Le [premier run](https://github.com/itsaam/vincitasks/actions/runs/46430761494) sur Python 3.12 a validé Ruff et les 8 tests. Le job a duré 10 s, dont 5 s pour `pip install`.

Dans le [run volontairement en échec](https://github.com/itsaam/vincitasks/actions/runs/46430841864), le test `test_health` attendait `ko` alors que l’API renvoyait `ok`. Le log indique `FAILED tests/test_tasks.py::test_health - AssertionError: assert 'ok' == 'ko'`. L’échec a été constaté 18 s après la fin du push (13:40:46 → 13:41:04 UTC). Ce retour rapide aide l’équipe à isoler le commit en cause et à corriger le problème avant la fusion.

Le commit fautif a été annulé avec `git revert`. Le [run suivant](https://github.com/itsaam/vincitasks/actions/runs/46430929810) est revenu au vert.

### TP 1C · Industrialisation du pipeline

Le job Ruff doit réussir avant les tests sur Python 3.11 et 3.12. Chaque job de test publie son rapport JUnit. Les deux archives sont disponibles même sur le [run en échec de l’étape 12](https://github.com/itsaam/vincitasks/actions/runs/46431691070).

#### Mesures de `pip install`

| Exécution | Python 3.11 | Python 3.12 |
| --- | ---: | ---: |
| Sans cache | [8 s](https://github.com/itsaam/vincitasks/actions/runs/46431128372/job/141891097042) | [7 s](https://github.com/itsaam/vincitasks/actions/runs/46431128372/job/141891097121) |
| Premier passage avec cache activé, cache vide | [5 s](https://github.com/itsaam/vincitasks/actions/runs/46431291588/job/141891670031) | [4 s](https://github.com/itsaam/vincitasks/actions/runs/46431291588/job/141891670084) |
| Première relance, cache restauré | [4 s](https://github.com/itsaam/vincitasks/actions/runs/46431291588/job/141892057441) | [3 s](https://github.com/itsaam/vincitasks/actions/runs/46431291588/job/141892057379) |
| Deuxième relance, cache restauré | [2 s](https://github.com/itsaam/vincitasks/actions/runs/46431291588/job/141892495095) | [3 s](https://github.com/itsaam/vincitasks/actions/runs/46431291588/job/141892495066) |

Les durées viennent de l’étape `pip install` des jobs GitHub Actions. Les logs confirment que le premier passage a créé les deux caches et que les deux relances les ont restaurés. La première restauration a réduit l’installation de 1 s sur chaque version par rapport au passage à froid. Les temps varient aussi entre les runners, comme le montre l’écart entre les deux exécutions parties sans cache réutilisable.

#### Protection de `main`

Le [ruleset](https://github.com/itsaam/vincitasks/rules/28384939) exige `Lint (ruff)`, `Test (Python 3.11)` et `Test (Python 3.12)`. La branche de la PR doit être à jour avec `main`. Le test de santé volontairement cassé a fait échouer les deux jobs de test et GitHub a désactivé le bouton de fusion. Un revert a [rétabli les trois checks](https://github.com/itsaam/vincitasks/actions/runs/46431926171).

![PR GitHub avec deux checks obligatoires en échec et bouton de fusion grisé](preuves/fusion-bloquee-ci.png)

Le badge du README pointe vers le workflow CI. Le groupe `ci-${{ github.ref }}` annule un run en cours lorsqu’un nouveau run démarre sur la même référence.

### Bonus · GitLab CI

Le [projet GitLab](https://gitlab.com/imlost/vincitasks) exécute Ruff avant les tests sur Python 3.11 et 3.12. Le [pipeline de la merge request](https://gitlab.com/imlost/vincitasks/-/pipelines/3133267942) permet de consulter les jobs et les rapports JUnit depuis le projet GitLab, dont l’accès est privé.

| Fonction | GitHub Actions | GitLab CI |
| --- | --- | --- |
| Déclenchement | `on.push` et `on.pull_request` filtrent sur `main`. | `workflow.rules` filtre les pushes sur la branche par défaut et les merge requests qui la ciblent. |
| Jobs et versions | `needs: lint` puis `strategy.matrix` avec `setup-python`. | `stages` et `needs: [lint]`, puis `parallel.matrix` sélectionne les images Docker Python. |
| Cache pip | `setup-python` gère le cache par version et fichier de dépendances. | `cache.key` combine la version Python et le contenu de `requirements-dev.txt` pour mettre en cache `.cache/pip/`. |
| Rapports JUnit | `upload-artifact` et `if: always()` rendent le XML téléchargeable. | `artifacts:reports:junit` affiche les résultats dans GitLab et `artifacts:when: always` conserve le XML téléchargeable même si pytest échoue. |
| Annulation | `concurrency` regroupe les runs par référence. | `workflow.auto_cancel` annule les jobs marqués `interruptible` quand un commit plus récent arrive sur la même référence. |

## Jour 2 – Build, versionnement et déploiement continu

### TP 2A · Construire et publier l’image

Le conteneur `vincitasks:local` est passé à l’état `healthy`. Sur le port 8000, `/health` a renvoyé `{"status":"ok","version":"0.0.1-local"}`. Gunicorn tournait avec l’UID `10001`. J’ai créé puis relu une tâche via l’API, avec la base SQLite dans `/tmp/vincitasks.db`.

Tailles affichées par `docker image ls` sur Linux amd64, après avoir construit les deux variantes du même Dockerfile.

| Base | Image | Espace disque |
| --- | --- | ---: |
| `python:3.12-slim` | `vincitasks:local` | 196 Mo |
| `python:3.12` | `vincitasks:local-full` | 1,62 Go |

Un tag comme `1.0.0` est un nom qui peut être réattribué à une autre image. Un digest `sha256:…` identifie le contenu exact d’un manifeste et permet de récupérer la même image même si le tag change.

Après la fusion de la [PR de conteneurisation](https://github.com/itsaam/vincitasks/pull/7), le tag Git annoté `v1.0.0` a déclenché la publication sur GHCR. Le [workflow de publication](https://github.com/itsaam/vincitasks/actions/runs/46625206590) a réutilisé le cache de build du premier passage sur `main`.

Les tags `1.0.0` et `sha-de525c1` renvoient le même digest avec `docker buildx imagetools inspect`. L’image téléchargée par ce digest a renvoyé `{"status":"ok","version":"1.0.0"}` sur `/health`. [Package GHCR](https://github.com/users/itsaam/packages/container/package/vincitasks)

```text
sha256:f684f86a2f0cf4bde6a7f7188af0b77579675f7e90fdd70b62cc9e402cfa6919
```

#### Captures et artefacts

Le terminal montre la taille des deux images, l’état `healthy`, la réponse de `/health`, l’UID `10001` et la base SQLite dans `/tmp`.

![Terminal des vérifications Docker](preuves/tp2a/docker-local.png)

La version GHCR affiche les deux tags et le digest complet. [Package `1.0.0`](https://github.com/itsaam/vincitasks/pkgs/container/vincitasks/1671228811?tag=1.0.0)

![Package GHCR avec les tags 1.0.0 et sha-de525c1 et leur digest](preuves/tp2a/package-ghcr-1.0.0.png)

Le run de publication du tag `v1.0.0` a réussi. Le fichier `.dockerbuild` est une copie de l’artefact GitHub Actions dont le SHA-256 a été vérifié. [Artefact Buildx](preuves/tp2a/vincitasks-v1.0.0.dockerbuild) · [Run CD](https://github.com/itsaam/vincitasks/actions/runs/46625206590#artifacts)

![Run CD réussi et artefact Buildx](preuves/tp2a/publication-v1.0.0.png)

Les deux rapports JUnit de la PR #7 contiennent chacun huit tests réussis. [Python 3.11](preuves/tp2a/junit-python-3.11.zip) · [Python 3.12](preuves/tp2a/junit-python-3.12.zip) · [Run CI](https://github.com/itsaam/vincitasks/actions/runs/46624921090#artifacts)

![CI de la PR 7 réussie et deux artefacts JUnit](preuves/tp2a/ci-pr-7.png)

### TP 2B · Déployer en recette et en production

Les deux environnements GitHub autorisent la branche `main` et les tags `v*`. La recette démarre après le build. La production attend la recette et l’approbation de `@itsaam`, seul reviewer pour ce TP réalisé en solo. [Configuration lue depuis l’API GitHub](preuves/tp2bc/environnements.json)

Les jobs déploient l’image par digest sur leurs runners et vérifient que `/health` renvoie `ok` avec la version attendue. En local, le script a lancé l’image GHCR `1.0.0` par digest et a bien refusé une version attendue différente.

Après la fusion de la [PR #10](https://github.com/itsaam/vincitasks/pull/10), GitHub a validé la recette et mis la production en attente. L’approbation du compte `@itsaam` a débloqué le job, puis `/health` a renvoyé la version `sha-70610d9`. [Exécution CD sur `main`](https://github.com/itsaam/vincitasks/actions/runs/46658495328)

![GitHub Actions attend l’approbation de production après la réussite de la recette](preuves/tp2bc/production-attente.png)

Le job a écrit dans `GITHUB_STEP_SUMMARY` le digest `sha256:8158d5e361cebd44c617a90064f6f9bad0c776ec1ae9520e2feb512acf7c9197`, la version `sha-70610d9`, le commit `70610d9e98acbec6ebc3bbb9ce7cd73477a50f83` et son auteur `blare`. La page publique du run n’affichait pas le contenu du résumé. La capture ci-dessous montre l’approbation et les données retrouvées dans le journal du job et l’API. [Job de production](https://github.com/itsaam/vincitasks/actions/runs/46658495328/job/142681871460)

![Approbation, test de fumée et données du résumé de production relevées dans GitHub Actions](preuves/tp2bc/production-resultat.png)

### TP 2C · Release et retour arrière

Le 1er décembre 2026 à 13 h 42 min 22 s UTC, GitHub Actions a créé la release `v1.1.0` après l’approbation et le test de fumée en production. L’image `1.1.0` est disponible sur GHCR avec le digest `sha256:cfd3c6cb9905e83e6beef7242b217052d605ae0edda4a40c8e3aa856db930ec6`. [Release `v1.1.0`](https://github.com/itsaam/vincitasks/releases/tag/v1.1.0) · [Run du tag et artefact Buildx](https://github.com/itsaam/vincitasks/actions/runs/46658870761#artifacts)

L’incrément mineur correspond à l’ajout de la livraison automatisée et du rollback sans rupture de l’API. Le champ `priorite`, ajouté au jour 1, était déjà présent dans le tag `v1.0.0`.

![Release GitHub v1.1.0 créée par GitHub Actions avec les notes automatiques](preuves/tp2bc/release-v1.1.0.png)

En simulation locale, j’ai démarré une image de test `1.1.0`, puis rétabli l’image GHCR `1.0.0`. Il s’est écoulé 3,374 s entre le lancement du script de restauration et la réponse attendue de `/health`. Un essai avec un tag inexistant a échoué et le conteneur `1.1.0` a continué de répondre.

![Terminal du déploiement par digest et de la simulation locale du rollback](preuves/tp2bc/essai-local.png)

Pour l’incident simulé sur GitHub Actions, la décision de revenir à `1.0.0` a été prise à 13 h 42 min 33 s UTC. Après approbation, le runner a tiré l’image `1.0.0`. Le test de fumée a réussi à 13 h 43 min 09 s UTC, soit **36 s** après la décision, attente d’approbation comprise. [Exécution du rollback](https://github.com/itsaam/vincitasks/actions/runs/46659219574) · [Horodatages](preuves/tp2bc/rollback-chronologie.json)

![Approbation et succès du rollback GitHub Actions vers la version 1.0.0](preuves/tp2bc/rollback-resultat.png)

Pour réduire le temps de restauration, on peut préparer le déclenchement du rollback avec la dernière version validée déjà sélectionnée et prévenir le reviewer dès que le job attend son approbation.

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

### TP 3A · Chasse aux secrets et durcissement

#### Inventaire initial

| Fichier et ligne | Règle Gitleaks | Vrai secret ou faux positif ? | Justification |
| --- | --- | --- | --- |
| Aucune correspondance | — | — | Gitleaks 8.30.1 a analysé 36 commits sur toutes les références locales et a terminé avec le code 0. |

Bandit n’a remonté aucune alerte `B105` sur `app/` et `wsgi.py`. Il a signalé trois alertes d’autres types (`B104`, `B608` et `B506`), à examiner lors du volet SAST. Gitleaks reconnaît des motifs de secrets dans les changements Git, y compris ceux retirés depuis. Bandit analyse l’arbre syntaxique du Python courant. `B105` repère notamment certaines chaînes littérales affectées à des noms qui ressemblent à un mot de passe. Les deux outils ont donc ici le même résultat pour les secrets, avec des périmètres différents.

#### Procédure en cas de secret réel

1. Prévenir immédiatement le RSSI, le responsable du dépôt et le propriétaire du service concerné. Relever l’heure de découverte, les références Git et le service affecté dans le ticket d’incident, en gardant la valeur du secret hors du ticket et des messages.
2. Révoquer ou désactiver le secret exposé en priorité, au plus tard dans les 24 h prévues par R1. Créer un remplaçant aux droits minimaux, le stocker dans le gestionnaire de secrets, mettre à jour les consommateurs puis vérifier que le remplaçant fonctionne et que l’ancien est rejeté.
3. Examiner les journaux du fournisseur et de l’application depuis la première exposition possible jusqu’à la révocation. Corréler horaires, adresses, opérations et volumes avec les usages attendus. Conserver les preuves, traiter les accès suspects avec le RSSI et documenter les périodes pour lesquelles les journaux manquent.
4. Examiner avec le RSSI si une purge coordonnée de l’historique est justifiée. Elle réduit l’exposition dans les références du dépôt, mais change les identifiants de commits et impose de resynchroniser les branches et les clones. Des copies peuvent subsister dans les forks, les caches et les sauvegardes. La révocation reste nécessaire dans tous les cas.

#### Configuration et contrôle des secrets

Dans la version de départ du dépôt, `SECRET_KEY`, `STORAGE_ACCESS_KEY_ID` et `STORAGE_SECRET_ACCESS_KEY` étaient déjà lus depuis l’environnement. Ils ont désormais une chaîne vide comme valeur de repli. La clé de production est enregistrée comme secret de l’environnement GitHub `production`. Le déploiement et le rollback exigent sa présence et `docker run -e SECRET_KEY` transmet la variable au conteneur. J’ai vérifié avec une valeur de test que Flask la reçoit et que le smoke test accepte la version attendue puis rejette une version différente. Le build Docker, Ruff et les 8 tests passent en local.

Le scan initial de l’historique est vert. Retirer une valeur d’un fichier n’efface pas le commit qui l’a introduite. Un scan historique échouerait encore si ce commit contenait une correspondance. `.gitleaksignore` ne comporte aucune empreinte puisque l’inventaire n’en a identifié aucune. Le workflow `Security` s’exécute sur les PR, sur les pushes dans `main` et à la demande. Après le scan de l’action, il parcourt l’historique complet, y compris les différences des commits de fusion, pour couvrir les commits au-delà de la première page de l’API des PR. L’action Gitleaks utilise la version `v3.0.0` sur Node 24, la `v2` de l’énoncé reposant sur Node 20.

Dans un clone local de test, j’ai installé le hook avec `pre-commit install`, puis tenté un commit avec un jeton factice au format GitHub. Le hook a remonté la règle `github-pat`, le commit a renvoyé le code 1 et `HEAD` n’a pas bougé. La valeur est masquée dans la sortie. L’API du dépôt confirme que Secret Scanning et Push Protection sont tous deux activés. [Réglages de sécurité](https://github.com/itsaam/vincitasks/settings/security_analysis)

![Sortie du terminal montrant le refus du commit par Gitleaks](preuves/tp3a/pre-commit-refus.png)

#### Durcissement des workflows et Dependabot

Chaque workflow GitHub déclare `permissions: {}`. Les jobs déclarent leurs droits propres. Par exemple, la publication de l’image a `packages: write`, le déploiement a `packages: read` et Gitleaks a `pull-requests: read` pour lire la liste des commits d’une PR. Les checkouts ne persistent pas les identifiants et `actions/checkout` et `actions/setup-python` sont épinglées à leur SHA complet, avec la version en commentaire. L’entrée du rollback transite par une variable d’environnement et aucune commande `run:` n’interpole directement `github.event`.

Dependabot est configuré pour vérifier chaque semaine les dépendances Python (`pip`), les actions GitHub et l’image Docker. Les propositions de mise à jour sont consultables après activation de la configuration sur `main`. [Suivi Dependabot](https://github.com/itsaam/vincitasks/network/updates)

### TP 3B · Pipeline de sécurité

Le [workflow Security](.github/workflows/security.yml) exécute cinq jobs en parallèle. Il se lance sur les pushes dans `main`, les PR vers `main`, manuellement, et prévoit une exécution le lundi à 6 h UTC. Gitleaks, Bandit, SCA et le scan de l’image sont les quatre contrôles prévus pour bloquer la fusion. Le job Semgrep produit un rapport SARIF et l’envoie à Code scanning. Ses alertes seules ne font pas échouer le scan Semgrep. [GitHub Actions](https://github.com/itsaam/vincitasks/actions/workflows/security.yml) · [Code scanning](https://github.com/itsaam/vincitasks/security/code-scanning)

#### Premier passage sur le code existant

Gitleaks ne détecte pas de secret. Bandit et pip-audit renvoient le code 1. Trivy FS ne détecte aucune vulnérabilité haute ou critique avec correctif dans le dépôt. Le scan de l’image locale renvoie le code 1 pour un paquet Debian. Le SBOM CycloneDX 1.6 local contient 104 composants. Le workflow archive le SBOM et le rapport d’image pendant 90 jours, même lorsque le scan d’image signale une vulnérabilité. [Résultats locaux](preuves/tp3b/resultats-locaux.json)

| Outil | Règle ou CVE | Fichier ou composant | Sévérité |
| --- | --- | --- | --- |
| Bandit | `B104` | `wsgi.py:6` | Moyenne |
| Bandit | `B608` | `app/routes.py:69` | Moyenne, confiance faible |
| Bandit | `B506` | `app/routes.py:77` | Moyenne |
| Semgrep | `avoid_app_run_with_bad_host` | `wsgi.py:6` | Avertissement |
| Semgrep | `tainted-sql-string` | `app/routes.py:69` | Erreur SARIF |
| Semgrep | `avoid-pyyaml-load` | `app/routes.py:77` | Erreur SARIF |
| Semgrep | `dependabot-missing-cooldown` | `.github/dependabot.yml:3, 7, 11` | Avertissement |
| Semgrep | `github-actions-mutable-action-tag` | `.github/workflows/cd.yml:24, 26, 36, 45, 68, 94`, `ci.yml:52`, `rollback.yml:25` | Avertissement |
| pip-audit | `CVE-2026-27205` | `requirements.txt:1`, Flask | Faible |
| pip-audit | `CVE-2024-49766` | `requirements.txt:2`, Werkzeug | Moyenne |
| pip-audit | `CVE-2024-49767` | `requirements.txt:2`, Werkzeug | Moyenne |
| pip-audit | `CVE-2025-66221` | `requirements.txt:2`, Werkzeug | Moyenne |
| pip-audit | `CVE-2026-21860` | `requirements.txt:2`, Werkzeug | Moyenne |
| pip-audit | `CVE-2026-27199` | `requirements.txt:2`, Werkzeug | Moyenne |
| pip-audit | `CVE-2026-102598` | `requirements.txt:2`, Werkzeug | Moyenne |
| pip-audit | `CVE-2024-56201` | `requirements.txt:3`, Jinja2 | Moyenne |
| pip-audit | `CVE-2024-56326` | `requirements.txt:3`, Jinja2 | Moyenne |
| pip-audit | `CVE-2025-27516` | `requirements.txt:3`, Jinja2 | Moyenne |
| pip-audit | `CVE-2024-35195` | `requirements.txt:6`, Requests | Moyenne |
| pip-audit | `CVE-2024-47081` | `requirements.txt:6`, Requests | Moyenne |
| pip-audit | `CVE-2026-25645` | `requirements.txt:6`, Requests | Moyenne |
| Trivy image | `CVE-2026-124851` | `libzstd1` dans l’image Debian 13.8 | Haute |

Pip-audit a émis 25 entrées pour 13 CVE distinctes. Les niveaux de sévérité viennent des avis GitHub associés, car pip-audit ne les indique pas. Trivy FS et Trivy image appliquent le même seuil, limité aux alertes hautes et critiques disposant d’un correctif. Les résultats d’image peuvent varier selon le digest de l’image de base et la version de la base Trivy.

### TP 3C · Remédiation, non-régression et conformité

#### Corrections et vérifications

J’ai écrit les trois tests ciblés avant de modifier le code. Ils ont échoué sur le commit `158d35d`, puis sont passés après correction. Les tests contrôlent la liaison du terme SQL, le choix du chargeur YAML et les paramètres transmis à Flask avec des entrées ordinaires. [Résultats avant et après](preuves/tp3c/non-regression.json)

| Constat | Échec avant correction | Correction et comportement vérifié |
| --- | --- | --- |
| Recherche SQL | La requête ne reçoit aucun paramètre séparé. | SQLite reçoit le terme via `?`. Une recherche contenant une apostrophe renvoie la tâche correspondante. |
| Import YAML | La route choisit le chargeur générique. | `yaml.safe_load` lit les listes de titres. Un document mal formé ou de structure inattendue reçoit un HTTP 400 et ne crée aucune tâche. |
| Serveur de développement | L’appel à Flask active le débogueur et écoute sur toutes les interfaces. | Le serveur de développement écoute sur `127.0.0.1:8000` et désactive explicitement le débogueur. Le conteneur conserve son entrée Gunicorn. |

Un titre qui ressemble à un nombre ou à une date doit être entre guillemets dans le YAML pour être lu comme une chaîne. Une date invalide reçoit aussi un HTTP 400.

La suite locale passe avec 17 tests. Les versions de Flask, Werkzeug, Jinja2, PyYAML et Requests ont été mises à jour. Pip-audit passe de 13 CVE distinctes à zéro résultat. Bandit passe de trois alertes moyennes à zéro au seuil configuré. Le Dockerfile installe le correctif Debian de `libzstd1` et conserve l’UID `10001`. Trivy image passe d’une alerte haute à zéro alerte haute ou critique avec correctif. Les actions restantes signalées pour leurs tags mutables sont épinglées à des SHA dans CI, CD et Rollback.

Semgrep passe de 14 alertes à trois recommandations de configuration sur le délai d’adoption des mises à jour Dependabot. Le smoke test local sur l’image reconstruite confirme le fonctionnement de `/health`, l’import et la recherche d’un titre et le code 400 sur un document YAML mal formé.

Le fichier `.trivyignore` contient un exemple fictif commenté, avec justification, approbateur et expiration de 14 jours. Aucune exclusion active n’a été nécessaire.

#### Matrice de conformité PSSI

| Règle | Contrôle automatisé | Où dans le pipeline | Preuve produite | Limite ou risque résiduel |
| --- | --- | --- | --- | --- |
| R1 | Scan de l’historique Git, hook pre-commit et Push Protection | `Security / Secrets`, hook local et GitHub | Run Gitleaks et capture du commit refusé | La détection repose sur des règles et la révocation sous 24 h reste une procédure humaine. |
| R2 | PR obligatoire et approbation de l’environnement `production` | Ruleset de `main`, `CD / deploy-production` | PR, historique d’approbation du déploiement | Revue humaine distincte de l’auteur non couverte pour un dépôt solo. Ajouter un second reviewer et interdire sa propre approbation. |
| R3 | Audit des dépendances et blocage des alertes hautes ou critiques corrigibles | `Security / SCA` et `Security / Image` | Rapports pip-audit et Trivy, checks de fusion | Les bases évoluent. Le workflow CD ne valide pas encore le digest exact qu’il publie. Refaire le contrôle sur cette image avant publication. |
| R4 | Analyse statique sur PR et blocage Bandit à partir de la gravité moyenne | `Security / SAST (Bandit)` et `Security / SAST (Semgrep)` | Journaux Bandit, rapport SARIF et alertes Code scanning | Semgrep sert au signalement. Les alertes hors du périmètre Bandit demandent une revue ou un contrôle bloquant complémentaire. |
| R5 | Image minimale, processus sans privilèges root et scan de l’image construite en CI | `Dockerfile` et `Security / Image` | Informations du build, UID en exécution, rapport Trivy | La publication de la même image scannée n’est pas garantie par le CD. Scanner l’image par digest dans le workflow de publication. |
| R6 | Génération d’un SBOM CycloneDX et rétention de 90 jours | `Security / Image` | Artefact `image-scan-and-sbom` | Le SBOM du workflow Security n’est pas attaché à chaque release. Associer à chaque version un SBOM de son digest publié. |
| R7 | Jetons à permissions explicites par job et clé stockée dans l’environnement GitHub | Workflows, environnement `production` et Docker | YAML des permissions et présence du secret par son nom | Les droits des comptes humains et les rotations demandent une revue périodique. |
| R8 | Non couverte | Aucun contrôle de validation ou d’expiration automatisé | Modèle commenté dans `.trivyignore` | Faire approuver les exceptions par le RSSI, puis vérifier leur durée et leur expiration dans la CI. |
| R9 | Non couverte | Le déploiement en recette vérifie `/health` | Journal du smoke test | Ajouter un contrôle DAST autorisé sur la recette avant le déploiement en production. |
| R10 | Rétention de 90 jours des journaux Actions et artefacts Security | Réglage GitHub Actions et `upload-artifact` | Dates d’expiration des artefacts | La suppression manuelle d’un run retire ses preuves. Archiver les preuves nécessaires au-delà de 90 jours. |

## Jour 4 – DAST, non-régression, performance du pipeline
