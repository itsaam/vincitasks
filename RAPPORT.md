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

## Jour 2 – Build, versionnement et déploiement continu

## Jour 3 – Sécurité dans le pipeline (secrets, SAST, SCA)

## Jour 4 – DAST, non-régression, performance du pipeline
