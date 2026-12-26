# KAIRO WHY — contrat d'intégration synthétique v1 (WHY-001)

**Statut : proposition G0 testable, sans intégration réelle.** Base d'intégration `c38d45a3f3f7ada46f4fb0ac864ec5331afa72f1`; AI-HQ épinglé `b2cdfc13668b915384146f14c31ff6b42a37f833`. WHY = GREENFIELD ; KAIRO = CONTINUATION/RECOVERY. Ce document est la frontière commune des tâches WHY-002 et WHY-003, pas une migration ni une promesse financière.

## 1. Audit et propriété des données

| Source lue | Constat | Contrat WHY |
|---|---|---|
| `app.js`, `CLAUDE.md`, architecture et règles métier | IIFE, `state`, `saveData()`, `switchToView()` ; objectifs moyen/long, projets, tâches, blocs, finance v1 | Ne pas appeler les fonctions privées depuis un script externe. Aucun accès à `boussole_v1_data`, réseau, GPS ou `saveData()` durant le pilote. Futur montage par un adaptateur explicitement injecté par KAIRO. |
| `docs/DATA_MODEL_V2.md`, `scripts/preview-v1-to-v2.js` | V2 proposé : `life_areas`, `goals`, `projects`, `tasks`, `calendar_events`, liens ; temps réel distinct du planifié | Référencer les ID canoniques sans écrire ; mapper v1→V2 en lecture seule lorsque la correspondance est disponible et approuvée. |
| `docs/MIGRATION_V1_TO_V2.md`, `AIHQ_RECOVERY.md` | Snapshot, parité, RLS, identité et rollback à valider avant lecture/écriture réelle | Aucun SQL, accès Supabase, export réel, migration ou rattachement de compte. Ne pas traiter une proposition comme un fait. |
| Prototype Finance fourni (logique uniquement) | périodes `k`, lignes `fin.id`, `branch=in/out/own`, `seg` ou `v` héritée, `from/to/a/b`, `freq`, `part`, `credit/down/rate/years/running` | Source expérimentale non canonique ; port d'import synthétique explicite ; ne pas accéder au stockage du prototype. |

Constats statiques sur la base exacte : `app.js` utilise `signInAnonymously()` et la table `boussole_data` ; le SQL V2 proposé active la RLS explicitement sur six tables seulement, et ne montre pas de protection complète des tables de liens/enfants. Les règles historiques « aucun backend » ne correspondent donc plus entièrement au code. Ce constat est limité au dépôt, sans interrogation d’un compte ni de la base réelle. Le choix de réaliser WHY hors du stockage parent élimine ce risque dans G1.

Le modèle V1 ne démontre pas des périodes de vie canoniques identiques à celles du prototype. Les périodes WHY dérivent d'un snapshot source et restent des sélections non mutantes. KAIRO possède les domaines, objectifs, projets, tâches, agenda et futur registre financier canonique. WHY possède scénarios, environnements, zones, composition visuelle, sélection temporelle et propositions. Le moteur de projection possède seulement ses résultats dérivés. Les sources personnelles restent privées. Aucun nom, image, identifiant utilisateur, historique ou montant réel dans ce contrat.

### Correspondances et ambiguïtés

- V1 `pillars` → référence domaine ; V2 `life_areas.id` et `goal_area_links` ; ne pas additionner un objectif multi-domaine comme plusieurs acquisitions.
- V1 `goals[].id`, `text`, `horizon`, `deadline` → `goalId`, libellé et date cible facultatifs ; V2 `goals.id`, `title`, `target_date`. Pas de conversion d'une date inconnue en échéance réelle. V1 `projects[].id` → `projectId`; V2 `projects.id`. V1 `tasks`/`blocks` et V2 `tasks`/`calendar_events` restent hors écriture WHY ; proposition de rétroplanning séparée et soumise à confirmation.
- V1 `finance.incomes/expenses/savingsGoals` ne donne pas une acquisition au sens du prototype ; ne pas assimiler un objectif d'épargne à une possession. Une période `P.k` stable devient `periodId` via table d'alias ; jamais index de tableau ni libellé comme ID. `p0` et titres ouverts nécessitent un mois de référence et une borne explicitement confirmés ; pas de date implicite dérivée de l'horloge.
- Ligne `fin.id` avec `branch=own` → `acquisitionId` unique ; `seg[0].from/a` représente date/prix selon `bought()`. Les flux `in/out` sont distincts et ne deviennent jamais des objets. Documenter l'origine et l'identité stable de chaque ligne. Les doublons d'ID sont rejetés, et une ligne d'emprunt dérivée ne doit pas être réimportée comme dépense supplémentaire.

## 2. Contrat intermodules (version 1)

Snapshot JSON portable, UTF-8 ; valeurs fictives uniquement pour G1. Tous les ID sont des chaînes stables, non vides, uniques dans leur collection et référencées par ID ; pas de génération à chaque rendu. `asOfMonth`, `startMonth`, `endMonth`, `purchaseMonth` et `selectedMonth` valident strictement `YYYY-MM` avec mois 01–12. Bornes inclusives. Chronologie mensuelle, curseur annuel = décembre de l'année sauf première/dernière année partielle (borner au scénario). Le renderer ne calcule aucun montant. Un snapshot a un `schemaVersion` ; modification explicite incrémente sa `revision`, jamais son ID. Un scénario peut référencer plusieurs périodes et plusieurs environnements ; un environnement appartient à un scénario. L'édition ne modifie ni une période source ni un autre scénario.

### Fixture canonique commune (nouvelle, synthétique)

```json
{
  "schemaVersion": 1,
  "revision": 1,
  "kind": "SYNTHETIC",
  "currency": "EUR",
  "asOfMonth": "2030-01",
  "source": {"type": "FIXTURE", "version": "why-contract-v1"},
  "periods": [{"periodId":"period-demo", "label":"Horizon fictif", "startMonth":"2030-01", "endMonth":"2034-12"}],
  "scenarios": [{"scenarioId":"scenario-demo", "label":"Scénario fictif", "periodIds":["period-demo"], "environmentIds":["env-main","env-coast"]}],
  "environments": [
    {"environmentId":"env-main", "scenarioId":"scenario-demo", "label":"Domaine des pins", "zoneIds":["zone-house","zone-garden"]},
    {"environmentId":"env-coast", "scenarioId":"scenario-demo", "label":"Atelier côtier", "zoneIds":["zone-workshop"]}
  ],
  "zones": [
    {"zoneId":"zone-house","environmentId":"env-main"},
    {"zoneId":"zone-garden","environmentId":"env-main"},
    {"zoneId":"zone-workshop","environmentId":"env-coast"}
  ],
  "acquisitions": [
    {"acquisitionId":"acq-house","label":"Maison fictive","purchaseMonth":"2031-06","priceCents":12000000,"payment":"CASH","downPaymentCents":null,"annualRunningCents":120000,"status":"TARGET","sourceRef":"synthetic:house"},
    {"acquisitionId":"acq-car","label":"Véhicule fictif","purchaseMonth":"2032-03","priceCents":2000000,"payment":"CASH","downPaymentCents":null,"annualRunningCents":12000,"status":"TARGET","sourceRef":"synthetic:car"},
    {"acquisitionId":"acq-workshop","label":"Atelier fictif","purchaseMonth":"2033-01","priceCents":5000000,"payment":"CREDIT","downPaymentCents":1000000,"annualRunningCents":0,"loan":{"annualRateBps":null,"termMonths":null},"status":"TARGET","sourceRef":"synthetic:workshop"}
  ],
  "scenarioAcquisitions": [{"scenarioId":"scenario-demo","acquisitionIds":["acq-house","acq-car","acq-workshop"]}],
  "instances": [
    {"instanceId":"obj-house","zoneId":"zone-house","acquisitionId":"acq-house","assetKey":"house-blockout","positionM":[0,0,0],"rotationRad":[0,0,0],"scale":[1,1,1]},
    {"instanceId":"obj-car-main","zoneId":"zone-garden","acquisitionId":"acq-car","assetKey":"car-blockout","positionM":[8,0,5],"rotationRad":[0,0,0],"scale":[1,1,1]},
    {"instanceId":"obj-car-coast","zoneId":"zone-workshop","acquisitionId":"acq-car","assetKey":"car-blockout","positionM":[4,0,2],"rotationRad":[0,0,0],"scale":[1,1,1]},
    {"instanceId":"obj-workshop","zoneId":"zone-workshop","acquisitionId":"acq-workshop","assetKey":"workshop-blockout","positionM":[0,0,0],"rotationRad":[0,0,0],"scale":[1,1,1]}
  ],
  "finance": {
    "openingCashCents": 15000000,
    "flows": [
      {"flowId":"flow-income","direction":"IN","fromMonth":"2030-01","toMonth":"2034-12","monthlyCents":300000},
      {"flowId":"flow-expense","direction":"OUT","fromMonth":"2030-01","toMonth":"2034-12","monthlyCents":200000}
    ],
    "assumptions": ["FLAT_MONTHLY_FLOWS", "NO_MARKET_VALUATION", "LOAN_TERMS_UNKNOWN"]
  },
  "view": {"scenarioId":"scenario-demo","environmentId":"env-main","selectedMonth":"2030-12","selectedInstanceId":null}
}
```

Les champs inconnus sont `null`, jamais zéro par convention. Les montants sont des centimes EUR en entiers sûrs ; les prix, apports, charges sont ≥0 ; `downPaymentCents <= priceCents` si connus ; trésorerie peut être négative. Dépassement d'entier sûr ou date invalide = erreur explicite. `status` source = TARGET, ACQUIRED_HYPOTHETICAL, CONSTRUCTION, HELD_HYPOTHETICAL, DISPOSED_HYPOTHETICAL ; pour G1 le statut stocké est TARGET et le statut dérivé au mois sélectionné devient ACQUIRED_HYPOTHETICAL à partir de `purchaseMonth`. Le rendu préachat peut afficher un fantôme/objectif, pas une possession. Une cession/construction non modélisée reste hors G1, ne pas inventer d'effet financier. Un scénario alternatif crée une révision/branche de scénario explicite ; une acquisition peut être référencée dans plusieurs scénarios, chacun calculé isolément ; jamais sommer des futurs alternatifs. Toute modification de prix/date d'une acquisition partagée nécessite de choisir la portée (toutes les références du scénario ou fork d'acquisition explicitement associé à une nouvelle variante), pas une copie silencieuse.

### Interface de scène (WHY-002)

Le renderer reçoit `snapshot`, un `scenarioId`, un `environmentId`, un `selectedMonth` et la projection temporelle dérivée. Il émet `selectInstance(instanceId)`, `changeEnvironment(environmentId)` et les interactions caméra ; la sélection résout `instance → zone → environment → acquisitionId`. Le même véhicule a deux instances visuelles mais un seul ID financier. L'instance représente une vue hypothétique, pas deux présences simultanées réelles. Repère monde métrique main droite, Y haut, angles radians, dimensions et caméra indépendante de la finance. SceneSpec paramétrique indépendant du moteur ; prévoir `sceneVersion`, assets locaux documentés/licenciés, caméra et hotspots, navigation clavier et alternative textuelle. G1 bloc géométrique navigable, original et non photoréaliste. Aucun réseau ni bibliothèque nouvelle non approuvée : la contrainte vanilla/IIFE/no ES modules du parent prévaut ; préférer un blockout Canvas/WebGL natif isolé. Si Three.js/Babylon apporte un gain, documenter une demande d'exception et benchmark avant adoption. Pas de modification de `app.js` dans WHY-002/003.

### Interface Finance et timeline (WHY-003)

`project(snapshot, scenarioId, selectedMonth)` pure et déterministe, retourne `{scenarioId, selectedMonth, openingCashCents, cashCents, incomeCents, expenseCents, purchaseCashCents, acquisitionStates, incomplete, missingFields}`. Les résultats cumulent les mois depuis `asOfMonth` inclus jusqu'au mois sélectionné inclus ; le calcul se fait chaque fois depuis l'ouverture, jamais depuis la dernière position du curseur. Les acquisitions sont sélectionnées par `scenarioAcquisitions`, dédupliquées par ID ; la géométrie n'est jamais une entrée de calcul. Achats comptant débités une fois, crédits débités de l'apport une fois ; charges mensuelles à partir du mois d'achat inclus. Pour distribuer un montant annuel entier non divisible par 12, utiliser quotient + un centime pour les premiers mois du cycle d'achat, explicitement et de façon déterministe (ne pas arrondir en euros flottants). Opposer l'inconnu au zéro : les termes manquants de crédit rendent la trésorerie totale future incomplète à partir de l'achat même si une sous-trajectoire connue peut être montrée. Aucun patrimoine net avant modèle de dette restante et valorisation ; `null` plutôt qu'un faux net. Revenus/dépenses récurrents en G1 sur bornes inclusives sans chevauchement de même ID. Refuser données ambiguës, références orphelines, IDs dupliqués, périodes incohérentes, devise différente et réel non autorisé.

### Projection Finance — limites constatées

Le prototype `at()` traite bornes inclusives, partage `part`, taux hebdomadaire 52/12 ou annuel 1/12, interpolation entre `a` et `b` et dépense ponctuelle distribuée sur un segment. `calc(P)` calcule des moyennes mensuelles par période et des charges de possession ; `purchases()` estime le cash avant achat, `project()` déroule les mois, ignore l'épargne reconnue comme transfert et utilise `paidNow` (apport ou prix). `loan()` peut calculer une mensualité théorique ; ne pas supposer que le solde de dette et les charges dérivées sont correctement réconciliés. Les filtres `kept`, `masked`, dates implicites, libellés de transferts, segments ouverts et données manquantes doivent être explicités et testés avant extension. En G1 seul le sous-ensemble normalisé ci-dessus est pris en charge ; les autres formats doivent être rejetés ou signalés non pris en charge, jamais convertis silencieusement. La réconciliation de parité du prototype (y compris les 46 marqueurs historiques qui ne constituent pas une réexécution) reste un jalon ultérieur.

## 3. Critères d'acceptation exécutables

À implémenter dans les suites réservées WHY-002/003/004. Attendus ci-dessous calculés sur la fixture, sans données réelles :

| Mois inclus | Cash connu (centimes) | État attendu |
|---|---:|---|
| 2030-12 | 16200000 | aucun achat |
| 2031-05 | 16700000 | maison cible |
| 2031-06 | 4790000 | achat maison une seule fois + première charge 10000 |
| 2032-02 | 5510000 | voiture cible |
| 2032-03 | 3599000 | achat voiture une fois, même si deux instances |
| 2032-12 | 4400000 | acquisition voiture toujours unique |
| 2033-01 | 3489000 | apport atelier débité ; projection incomplète, mensualité inconnue |

- Navigation caméra, sélection clavier/tactile, fiche liée au bon ID, changement d'environnement ; aucun double comptage après ouverture de deux instances du véhicule.
- Timeline avancer/reculer, sélection et rendu reproductibles, achat visible à la date inclusive, changement de date/prix testé avec retour à la révision initiale.
- Validation et sérialisation JSON, import invalidé sans effacer le dernier état valide ; persistance uniquement namespace `kairo.why.synthetic.v1` (ou injection mémoire en test). Export et réouverture rétablissent scénario, mois, sélection et révision. Aucun accès aux clés KAIRO/Finance existantes.
- Contrôler explicitement les dates invalides, montant non entier/sûr, doublons, liens cassés, devise, donnée réelle et mensualité inconnue. Vérifier absence de requêtes externes et de migration.
- Au gate WHY-004 : lancer preview sur un serveur local statique strictement fictif, navigateur réel avec tests desktop/mobile, captures et mesures FPS/chargement avec environnement, limites indiquées. Aucune publication production. Ne jamais présenter le plan de test comme test exécuté.

## 4. État de validation et portes

Cette tâche ne modifie que `docs/why/contract.md`. Les sources de base ont été extraites au commit d'intégration et les blobs locaux vérifiés par `git hash-object` pour les fichiers exécutés. Réexécution producteur : `python -m unittest discover -s interop/tests -v` **9/9**, `node --test tests/kairo-v2-migration.test.js` **2/2**, `node --check app.js` **PASS**, Python 3.12.16 / Node 24.24.0. Ce sont des tests de base, pas du futur module. Contrôle producteur de la fixture : parsing JSON, intégrité des références zone/acquisition/scénario, 4 instances pour 3 acquisitions, recalcul arithmétique indépendant des 7 soldes connus **7/7 PASS** (sans mensualité inconnue). À réexécuter indépendamment ; ce contrôle n’est pas le moteur futur. Aucun prototype fonctionnel ne relève de WHY-001 ; pas de preview à prétendre ici.

Transport : CLI épinglée identique au dépôt AI-HQ. TLS Git direct indisponible ; préparation de la transition via le CLI avec adaptateur temporaire de transport GitHub (références exactes, commit parent et mise à jour non forcée avec SHA attendu). Pas de désactivation TLS ; pas de changement du protocole dans le dépôt. Playwright disponible, son navigateur par défaut absent ; Chromium système ne démarre pas. Débloquer le navigateur sans dépense avant WHY-004. Claude Code non disponible ici, revue inter-fournisseur non réalisée. Les dépendances WHY-002/003 restent bloquées jusqu'à REVIEW indépendant puis VERIFIED et intégration du contrat sur `feat/kairo-why`. Aucun merge master.

**Next :** reviewer Anthropic habilité, au SHA exact de WHY-001, vérifier contrat, fixture/attendus, relancer tests de base et enregistrer le résultat via le CLI. Après revue et intégration feature uniquement, deux tâches disjointes peuvent être attribuées.
