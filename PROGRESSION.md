# Journal de bord

## Niveau actuel : 1-2 (Premier contact LLM, puis les stats). Niveau 0 gagné le 2026-10-29 🏆

La finalité : `FINALITE.md`. Les règles et la roadmap : `CLAUDE.md`.

### Niveau 0 (terminé)
`main.py` écrit à la main (7 candidats, formule 1,2 × buts + passes + titres), deux machines synchronisées par GitHub, vérité terrain 2026 dans `donnees/`, première métrique d'eval (somme des écarts = 12), théorie « Building effective agents », boss fight gagné à la 2e revanche. Détail dans `HISTORIQUE.md`.

### Missions des niveaux 1-2 (durée fixe : 5 semaines, fin visée le 2026-12-21)
- [x] **2.0 Premier appel LLM : Oracle v0.5** (zone noyau), validée le 2026-11-27. Script `prediction_llm.py` : il envoie les stats des candidats de `main.py` à un LLM, récupère un classement en sortie structurée (Pydantic) et le mesure avec `verdict()`, comme la baseline (écart 12).
  - Spec validée : en entrée nom, club, buts, passes, titres ; jamais `RANG_REEL`, ni le score de la formule, ni le barème ; en sortie les 7 classés avec une phrase de justification.
  - **Résultats du 2026-11-16** (`gemini-3.5-flash-lite`, 1 appel chacun) : sonde de contamination propre (le modèle s'arrête à mars 2026, ne connaît pas le vainqueur). Essai 1 : réponse refusée par `verifier()` (club collé au nom, prompt ambigu), écart 18 relu à la main. Essai 2, prompt clarifié : **écart 8, contre 12 pour la baseline**. 18 puis 8 montre surtout la variance, pas une victoire : à mesurer sur plusieurs appels au niveau 3.
- [x] 1.1 Source de données : **API-Football retenu** (football-data.org éliminé : pas de stats par joueur en gratuit). Premier appel réussi (`essai_api.py`) : le gratuit couvre les saisons 2022 à 2024, 100 requêtes par jour. Saison 25/26 : un mois du plan Pro au moment du backtest (décidé le 2026-11-16).
- [ ] 1.2 Ingestion (`ingestion.py` généré le 27/11, testé sur de fausses réponses, à lancer sur Haaland PL 24/25) API-Football → DuckDB (zone plomberie) : stats par match d'un joueur, puis des 30 nommés d'une édition. **Les données sont dynamiques (rappel de Yanis, 2026-11-16)** : l'ingestion doit pouvoir être relancée pour rafraîchir les stats, et chaque prédiction porte la date de ses données. L'automatisation (chaque semaine) arrive avec n8n ou Cloud Scheduler.
- [ ] 1.3 Tests pytest sur l'ingestion (ce qui entre, ce qui sort).
- [ ] 2.1 Oracle v1 : le LLM classe les 30 nommés d'une édition à partir de DuckDB.
- [ ] 2.2 Première page Streamlit qui affiche l'Oracle v1.
- [ ] Revue globale, puis boss fight des niveaux 1-2.

## Prochaine session : contexte

- **Titre de la prochaine session :** `[1.2] Ingestion API-Football → DuckDB` (suite).
- **Où on en est (27/11) :** `ingestion.py` est écrit, et testé sur de fausses réponses. Il faut maintenant le lancer sur Haaland PL 24/25 (environ 40 requêtes), puis **vérifier les totaux** (buts, passes) contre un site de référence : c'est le critère de fini. Le `.env` du laptop est refait (deux clés). Ensuite : Yanis dit ce qui entre et ce qui sort de chacune des 3 étapes, puis 1.3 (pytest, en rejouant des réponses enregistrées).
- **Décision du 27/11 : on travaille en session locale** (Claude Code sur la machine, dans le dossier du repo), pas dans le cloud. Raisons : la clé reste sur la machine, Claude voit la sortie des scripts, et on commite au fil de l'eau.
- **Mission 1.2 (zone plomberie) :** Claude génère. Yanis doit savoir dire ce qui entre, ce qui sort, et avoir un test qui le prouve (la 1.3 suit). Commencer par **un joueur, une saison** (stats par match : date, adversaire, minutes, buts, passes), en club **et en sélection**. Une table brute, puis une couche propre en SQL simple. L'ingestion doit pouvoir être **relancée** (rafraîchissement) et noter la **date des données**. Attention au quota : 100 requêtes par jour, donc mettre les réponses de l'API en cache sur disque, comme `cache_llm/`.
- **Git : la session du 27/11 s'est déroulée dans le cloud,** sur la branche `claude/determined-knuth-i2hqot`. Avant toute chose, vérifier que Yanis l'a fusionnée dans `main` (sinon : `git checkout main`, `git pull origin claude/determined-knuth-i2hqot`, `git push`).
- **Option courte, remise à plus tard :** verrouiller les 7 noms dans le schéma Pydantic (enum).
- **Comment marche `prediction_llm.py` :** `construire_prompt()` (fiches triées par ordre alphabétique) ; `appeler_llm(prompt, schema)` (cache `cache_llm/` nommé par l'empreinte modèle + prompt + schéma, confirmation `o/n`, journal `journal_llm.jsonl`) ; `Classement` = liste de `Ligne` dont le rang est la position dans la liste ; `verifier()` contrôle les noms (le schéma garantit la forme, pas le fond) ; sonde de contamination en premier.
- **Fournisseur LLM : Gemini gratuit** (clé `GEMINI_API_KEY` dans `.env`, PC fixe seulement). SDK `google-genai` 3.3.0 : `client.interactions.create(model=, input=, response_format={...})`, `.output_text`, `.usage.total_input_tokens` / `total_output_tokens`. `gemini-3.5-flash-lite` pour la mise au point, `gemini-4-hydrogen` pour une mesure à garder. Jamais de donnée personnelle dans un prompt. Anthropic au niveau 3 (skill `claude-api`).
- **Budget LLM :** règle dans `CLAUDE.md`. Claude annonce chaque appel, Yanis le lance.
- **Dette notée pour le niveau 3 (evals) :** répéter les appels et faire la moyenne (variance 18 puis 8) ; le barème v0 ; les stats en sélection ignorées ; partir des **30 nommés** ; ne comparer que des rangs pris sur le même ensemble ; le critère « décisif et impressionnant » absent ; chaque juré vote pour un top 10 ; contamination partielle possible (Gemini connaît la saison jusqu'en mars 2026) : parade des joueurs anonymisés.
- **Points fragiles de Yanis (5 au plus) :**
  1. Annonce « tout est fait » alors que c'est partiel, et saute une question quand il y en a deux : lui faire répondre à chaque partie.
  2. En zone noyau, confond vite ce qui est du code, du commentaire et du prompt (progrès le 27/11 sur l'empreinte) : faire reformuler avec ses mots.
  3. Sature vite sur la spec et sur les questions empilées : rappeler à quoi sert le fichier, 1 ou 2 questions par message, puis du concret.
  4. Eval honnête : voit la comparabilité, oublie la fuite de la vérité terrain. Lance des appels LLM « pour rigoler » (`adam`) : rappeler qu'on rejoue le cache.
  5. Une nouvelle idée de produit : une ligne au parking de `VISION.md`, puis retour à la mission.
- **Points forts :** a repéré seul la contamination, a demandé seul une règle de budget. Relecture de la 2.0 propre : cache et empreinte, rang = position, forme contre fond. Se débloque seul en lisant les erreurs, expérimente dans le terminal.
- **Deux machines :** push, pull, nouvelle session, puis « on reprend ». Clé Gemini à recopier sur le laptop.
- **Environnement :** Windows, PowerShell, Python 3.13. Venv : `.\.venv\Scripts\Activate.ps1`. `pip install -r requirements.txt`. Remote `origin` = github.com/YanisFr77/ballon-dor-tracker.
- **Écoute en voiture :** `podcasts.md`.

## Révisions

Une question flash au « on reprend » sur une notion dont la date est passée (règle dans `CLAUDE.md`). Réussie : J+7, puis J+21, puis la notion sort. Oubliée : J+2. Cinq notions au plus, d'AI engineering seulement.

| Notion | Prochaine révision |
|---|---|
| Workflow contre agent (qui choisit le chemin ?) | 2026-11-16 |
| Les 5 patterns de « Building effective agents » (noms + quand les utiliser) | 2026-11-16 |
| Contamination par la mémoire du LLM, et ses parades | 2026-11-23 (réussie le 16/11 : repérée seul avant le premier appel) |
| Eval honnête : ne jamais changer la prédiction après avoir vu la vérité terrain | 2026-11-29 (à moitié le 27/11 : comparabilité vue, fuite de la vérité terrain oubliée) |

## Historique des sessions

Résumé de 3 à 5 lignes par session. Le détail des anciennes sessions est dans `HISTORIQUE.md`, qui n'est pas lu au démarrage.

### 2026-10-23 : Orientation et venv (0.1 étapes 1-2)
- Cadre posé : objectif AI engineer, contrat prof/élève, rythme selon les mois.
- Venv réussi au 3e essai (l'argument de `venv` est le dossier du venv). Activation débloquée seul (`Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`). `.gitignore` racine OK.

### 2026-10-24 : Git, GitHub et extension VS Code (0.1 étape 3)
- `git init`, branche `main`, premier commit, push réussi via Git Credential Manager.
- Extension Claude Code installée. VS Code active le venv tout seul (preuve dans un nouveau terminal).
- Leçons : `.git` contient tout l'historique local ; Git cherche `.git` dans les dossiers parents, VS Code cherche `.venv` à la racine du dossier ouvert.

### 2026-10-24 : Recadrage, puis `main.py` (0.1 étape 4 validée ✅)
- **Décisions :** mode copilote à partir du niveau 1 (spec par Yanis, code par l'IA, relecture). Le projet devient un analyste foot multi-agents, l'Oracle Ballon d'Or sert de benchmark d'eval. Roadmap réécrite dans `CLAUDE.md`.
- `main.py` : la dataclass (venue de Gemini) a été remplacée par une classe écrite à la main. `self` et `__init__` sont compris. Il y a 5 candidats, des arguments nommés, et un barème des titres en v0 (CDM de Yamal vérifiée : l'Espagne a gagné le Mondial 2026).
- Score, tri avec `key=Joueur.score` (expliqué avec ses mots après un premier collage d'IA) et affichage : le classement attendu est obtenu. Données corrigées par Claude depuis Transfermarkt. Leçons : tri sur place, fonction passée sans parenthèses, conflit d'écriture quand deux agents modifient le même fichier.
- `PROGRESSION.md` compacté à la demande de Yanis : historique résumé, détail archivé dans `HISTORIQUE.md`.

### 2026-10-24 : Le transfert (0.2 validée ✅)
- Échauffement : `list[Joueur]` corrigé, `.get()` contre `[]` testé dans le terminal, principe du fail fast compris, `BAREME_TITRES[t]` adopté.
- Laptop : repo cloné (leçon : `git clone` crée lui-même le dossier), identité gmail en local, venv recréé. Le push est d'abord refusé à cause du compte de la fac (`yanis-saclay`) enregistré dans le Credential Manager, puis corrigé. Leçon : l'identité et l'authentification sont deux choses différentes.
- Pedri ajouté en 6e candidat (commit `72cbf33`), 5e avec 79,4 pts. La boucle laptop → GitHub → PC fixe fonctionne.
- `aide_memoire.md` créé. Nouvelle règle dans `CLAUDE.md` : 1 ou 2 questions par message au maximum.
- Revue globale du projet à la demande de Yanis. 4 propositions intégrées dans `CLAUDE.md` : tranche verticale (Streamlit dès le niveau 2), contamination du backtest et top 30, choix d'une source de données avec API, et ajout de pytest, Pydantic et Docker. Découverte : `main.py` prédit en fait l'édition **2026**, dont la cérémonie a lieu le 26/10, d'où la mission 0.3 « Le verdict ».

### 2026-10-24/25 : Théorie et vision produit
- « Building effective agents », lu en français (traduction du navigateur, plus un lexique). Questions 1 et 2 validées après correction (« déterministe » trop fort, critère « code / no-code » faux). Notion de framework expliquée. Il reste la question 3.
- Aparté de Yanis sur la finalité de l'app (pronostics avec des points, équipe en 5 contre 5, simulation de carrière, premium, communautés), avec la contrainte halal. Revue complète dans `VISION.md` ; la décision reste à prendre.
- Nouvelle règle dans `CLAUDE.md` : une revue globale du projet à chaque fin de niveau.

### 2026-10-27 : Le verdict (0.3 validée ✅)
- Ballon d'Or 2026 : Kane, Mbappé, Yamal, Rodri, Messi. Podium trouvé 2/3. Top 30 officiel enregistré dans `donnees/`.
- Bonne analyse de Yanis : il a repéré seul le biais de sélection (6 candidats contre 30 nommés), et passé les 3 critères officiels en revue avec justesse. Correction : chaque juré vote pour un top 10, pas pour un top 30.

### 2026-10-27/28 : Théorie, question 3 (théorie validée ✅)
- D'abord « prompt chaining » pour décrire en fait un orchestrator-workers mélangé avec du routing. Puis un bon critère (des sous-tâches imprévisibles), mais un exemple à un seul worker.
- Validé avec « Kane ou Mbappé pour le Ballon d'Or ? » (stats + actu). Retenu : routing pour les questions simples, orchestrator-workers pour les complexes.

### 2026-10-29 : Boss fight du niveau 0 gagné (PC)
- Défi pas encore fait (rien de pushé). Revanche du quiz : 1,5/3, perdue. Les idées sont là, la précision manque : bonne réponse abandonnée (`git log`), routing confondu avec orchestrator-workers, parade qui vise la mauvaise fuite.
- Défi gagné après une correction (commit `d74348a`, total des écarts = 12). Leçon clé : Pedri remplacé par Olise après le verdict, c'est une fuite ; un joueur hors du top 30 a quand même un rang connu parmi les candidats (le dernier).
- Revanche n°2 du quiz : 3/3. **Niveau 0 gagné** 🏆. Suite : niveau 1, choix de la source de données.

### 2026-11-16 : Revue complète après 18 jours de pause
- Passe sur tout le projet à la demande de Yanis. Constat : socle sain, mais trop de cérémonie et le LLM arrivait trop tard.
- **Décisions validées par Yanis**, appliquées dans `CLAUDE.md` : contrat en deux zones (noyau et plomberie), niveaux 1-2 joués ensemble avec le LLM d'abord, durée fixe par niveau, suivi allégé, données 25/26 via un mois payant au moment du backtest.
- **Finalité tranchée : Analyste + Oracle**, écrite dans `FINALITE.md` (nouveau). `VISION.md` gelé jusqu'à la fin du niveau 3. Idée 4 (vidéos tactiques sur TikTok) : au parking, canal de sortie après le niveau 6.
- `podcasts.md` créé pour les trajets en voiture. Ce fichier a été allégé, le détail est archivé dans `HISTORIQUE.md`.

### 2026-11-16 (soir) : Premier appel LLM (2.0, presque finie)
- Gemini gratuit choisi après une question franche de Yanis sur le biais de Claude. Règle « Budget LLM » ajoutée à `CLAUDE.md`.
- `prediction_llm.py` : sonde de contamination propre, essai 1 refusé (prompt ambigu, écart 18), essai 2 à 8 contre 12 pour la baseline. Leçon : un appel n'est pas une mesure.
- Relecture commencée, pas finie. `main.py` laissé avec un joueur de test (`adam`) à retirer. Commit `f9c89ac` par Yanis.

### 2026-11-27 : Fin de la relecture (2.0 validée ✅, cloud)
- `adam` retiré par Yanis, `main.py` revient à 12. Le 4e appel était inutile : le prompt a changé, donc l'empreinte aussi, donc il n'y avait pas de cache.
- Relecture validée : rang = position dans la liste (la `description` du champ fait partie du prompt), `verifier()` attrape ce que Pydantic laisse passer (nom mal écrit, doublon, oubli).
- Révision « eval honnête » réussie à moitié, elle revient à J+2.
