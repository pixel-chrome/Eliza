# Tableau de Bord Technical Consultant + API Bridge

Ce depot contient deux applications:

- `frontend/`: application web Single Page en Next.js (React) avec une interface dashboard sombre.
- `backend/`: service FastAPI qui relie l'ingestion de depot GitHub et un flux de chat RAG style Pole 3.

## Fonctionnalites

### Frontend (Next.js)

- Champ URL + bouton `Analyser` pour ingerer un projet GitHub.
- Dashboard en ecran partage:
	- gauche: chatbot avec bulles de messages,
	- droite: panneau d'affichage dynamique.
- Integration Mermaid:
	- si un message assistant contient du code Mermaid (par exemple `graph TD`), il est rendu en diagramme visuel.
- Blocs de code avec coloration syntaxique (Prism via `react-syntax-highlighter`).
- Style visuel dark mode adapte aux usages techniques/SaaS.

### Backend (FastAPI)

- `POST /ingest`
	- accepte une URL GitHub,
	- clone le depot avec GitPython dans un dossier temporaire de session,
	- filtre les artefacts non source (`.git`, `node_modules`, images, binaires),
	- indexe les fichiers source pour la recherche.
- `POST /chat`
	- recoit la question utilisateur + `session_id`,
	- recupere les chunks de code pertinents (etape RAG),
	- genere une reponse depuis le contexte recupere,
	- peut emettre des blocs Mermaid pour les questions orientees architecture.
- Memoire de session:
	- chaque session conserve le contexte du depot actif entre les messages.
- Contraintes de securite:
	- taille max du depot clone,
	- nombre max de fichiers source,
	- volume total max de source,
	- taille max par fichier,
	- nettoyage des sessions expirees (TTL).

## Lancer le Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5-coder:3b
ollama serve
PYTHONPATH="$(pwd)/.." python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Variables d'environnement optionnelles:

- `MAX_REPO_SIZE_MB` (defaut `75`)
- `MAX_SOURCE_FILES` (defaut `2000`)
- `MAX_SOURCE_BYTES_MB` (defaut `30`)
- `MAX_SINGLE_FILE_MB` (defaut `3`)
- `SESSION_TTL_MINUTES` (defaut `180`)
- `RAG_TOP_K` (defaut `3`)
- `CORS_ORIGINS` (defaut `http://localhost:3000,http://127.0.0.1:3000`)
- `OLLAMA_BASE_URL` (defaut `http://127.0.0.1:11434`)
- `OLLAMA_MODEL` (defaut `qwen2.5-coder:3b`)
- `OLLAMA_TIMEOUT_SECONDS` (defaut `120`)
- `OLLAMA_TEMPERATURE` (defaut `0.5`)

## Lancer le Frontend

```bash
cd frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

Ouvrir `http://localhost:3000`.

## Contrats API

### `POST /ingest`

Requete:

```json
{
	"github_url": "https://github.com/owner/repo",
	"session_id": null
}
```

Reponse:

```json
{
	"session_id": "uuid",
	"github_url": "https://github.com/owner/repo",
	"file_count": 125,
	"total_bytes": 893412,
	"message": "Repository ingested successfully"
}
```

## Point Buiness

Cette section mappe explicitement les attentes du sujet (business, ethique, fonctionnalites, experience, promotion, delivery/keynote) a la solution implementee dans ce depot.

### 1) Strategie marketing (targets, besoins, objectifs, valeur, ROI, KPIs)

Positionnement:
- Produit: assistant technique conversationnel pour audit, comprehension et acceleration de projets software via ingestion GitHub + chat RAG.
- Cible principale: CTO, lead dev, consultant technique, equipe produit/engineering.
- Cible secondaire: etudiants en architecture logicielle, freelances en audit codebase.

Besoins couverts:
- Comprendre rapidement une base de code inconnue.
- Reduire le temps d'onboarding technique.
- Produire des reponses contextualisees (avec extraits de code sources).
- Obtenir des representations visuelles de l'architecture (Mermaid) pour communiquer plus vite.

Objectifs business:
- Acquisition: proposer une interface web immediate (URL GitHub + analyse) pour favoriser l'essai.
- Retention: conserver le contexte par session (`session_id`) pour enchainer les questions sans reconfigurer.
- Automatisation: reponses techniques semi-automatisees sur architecture, fichiers critiques, logique applicative.
- Communication: transformer des structures de code en supports lisibles (diagrammes).

Chaine de valeur:
- Ingestion selective du depot (`POST /ingest`) -> indexation des sources pertinentes ->
- retrieval de chunks pertinents (`POST /chat`) ->
- generation de reponse contextualisee ->
- restitution lisible (chat + code + Mermaid) pour faciliter la decision.

ROI estime (approche simple):
- Gain de temps sur audit initial et transfert de connaissance.
- Reduction des iterations de recherche manuelle dans le code.
- Acceleration de la production de supports d'architecture.

KPIs recommandes:
- Temps moyen pour identifier les modules cles d'un repo.
- Taux de reponses jugees "utiles" par les utilisateurs (feedback binaire utile/non utile).
- Nombre moyen de questions necessaires avant action exploitable.
- Taux de sessions avec diagrammes Mermaid exploites en revue technique.
- Latence moyenne d'une requete `/chat` et taux d'echec API.

### 2) Considerations ethiques

Risques identifies:
- Sur-confiance dans les reponses du chatbot (effet ELIZA applique au contexte technique).
- Hallucinations eventuelles du modele local.
- Exposition involontaire de donnees sensibles dans les depots analyses.
- Biais de couverture lies aux chunks recuperes (RAG top-k).

Mesures deja presentes dans le projet:
- Contraintes de securite d'ingestion (taille repo, nombre de fichiers, taille totale source, taille max fichier).
- Filtrage d'artefacts non source (`.git`, binaires, images, `node_modules`).
- Isolation par session et expiration TTL pour limiter la retention de donnees.
- Parametrage explicite du moteur local (Ollama) et des limites de timeout.

Bonnes pratiques recommandees pour la soutenance:
- Preciser que l'outil assiste l'analyse mais ne remplace pas une revue humaine.
- Eviter l'ingestion de depots prives sensibles sans cadre de gouvernance.
- Ajouter un avertissement UI sur la verification necessaire des sorties critiques.

### 3) Chatbot fonctionnel et testable

Etat de conformite:
- Interface texte operationnelle cote frontend (chat en bulles).
- Mecanisme de reponse operationnel cote backend via pipeline ingestion + RAG + generation.
- Contrats API explicites (`/ingest`, `/chat`) documentes dans ce README.
- Test manuel reproductible en local via les commandes de lancement backend/frontend.

Scenario de test minimal:
1. Lancer backend puis frontend.
2. Soumettre une URL GitHub avec `Analyser`.
3. Poser une question ciblee (ex: "Explique l'architecture backend").
4. Verifier la presence de contexte source (`relevant_chunks`) et, selon la question, d'un bloc Mermaid.

### 4) Landing page et promotion du produit

Le frontend actuel sert a la fois d'interface d'usage et de vitrine produit:
- Identite visuelle technique (dashboard sombre, composants chat/code/diagramme).
- Demonstration immediate de la proposition de valeur (depot -> analyse -> reponse exploitable).
- Mise en avant de cas d'usage concrets: architecture, comprehension module, support onboarding.