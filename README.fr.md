# Smart Screen

[English](README.md) · [中文](README.zh.md) · **Français**

Smart Screen est une plateforme d'affichage dynamique auto-hébergée, destinée aux halls d'accueil et aux espaces partagés. Elle réunit sur un seul écran lumineux et configurable la culture d'entreprise, les services du quotidien (horloge, météo, métro et RER parisiens), la publicité et les annonces aux collaborateurs.

L'affichage repose sur un modèle simple : **appareil → disposition → zones → liste de lecture → média**. Un appareil peut utiliser l'une des cinq dispositions intégrées ou une grille personnalisée, et chaque zone média possède sa propre liste ordonnée. Chaque client dispose d'une instance indépendante, avec sa base SQLite et son dossier de médias.

**Version actuelle : `1.9.0`.**

## Fonctionnalités

| Domaine | Capacité |
| --- | --- |
| Affichage | Écran lumineux et responsive sur `/display` ; `?device=KEY` sélectionne un appareil |
| Dispositions | Cinq modèles intégrés et des dispositions personnalisées ; aperçu des zones ; contrôle des limites et des chevauchements |
| Zones | Zones `media` avec listes de lecture ; zones `service` avec horloge, météo et transports |
| Médias | Images affichées selon leur durée (3 à 300 s) ; vidéos lues jusqu'à la fin ; fond flouté et légende en verre |
| Publicité | Images JPG/PNG/GIF affectées à une zone média ; 8 s par défaut |
| Annonces | Bandeau commun à tous les écrans : information, anniversaire, événement, bienvenue ; priorité et fenêtre de diffusion |
| Appareils | Plusieurs écrans par installation, chacun avec sa disposition, ses services, son fuseau et sa langue |
| Données réelles | Météo Open-Meteo par défaut ; métro et RER via PRIM/Navitia avec une clé API |
| Administration | Cinq onglets : médiathèque, publicités, annonces, écrans, dispositions |
| Actualisation | Chaque écran récupère sa configuration toutes les 60 secondes |
| Résilience | Dernière configuration valide dans `localStorage` ; service worker pour les médias et les ressources |
| Langues | Écran en anglais, français, chinois, allemand et espagnol |
| Sécurité | Authentification Basic Auth ; contrôle de l'extension, du type MIME et de la signature ; noms UUID |
| Qualité | 26 tests automatisés : 18 API + 8 fournisseurs |

## Architecture

```text
Navigateur (écran / administration)
        │  /api, /uploads
        ▼
   Nginx (proxy same-origin, facultatif)
        │
        ▼
   API Express 5 ── SQLite (database.sqlite)
        │
        └── uploads/ (fichiers médias)
```

- **Frontend :** Vue 3 Composition API, Vue Router 5, Vite 8, Axios.
- **Backend :** Node.js 22+, Express 5, Multer, `express-basic-auth`, `better-sqlite3`.
- **Déploiement :** un processus Node et un fichier SQLite par client ; Nginx sert le frontend compilé et relaie `/api` et `/uploads`.

## Prérequis

- Node.js **22 ou supérieur** et npm.
- Facultatif : une clé API PRIM gratuite pour le métro et le RER en temps réel. La météo fonctionne sans clé via Open-Meteo.

## Démarrage rapide

### 1. Backend

```powershell
cd backend
npm install
Copy-Item .env.example .env
# Modifier .env et définir un vrai ADMIN_PASSWORD.
# Les mots de passe d'exemple et ceux contenant ":" sont refusés au démarrage.
npm start
```

L'API écoute sur `http://localhost:3000`. Médias de démonstration facultatifs (insérés uniquement si la médiathèque est vide) :

```powershell
npm run seed
```

### 2. Frontend

Dans un second terminal :

```powershell
cd frontend
npm install
npm run dev
```

Ouvrir :

- Écran par défaut : `http://localhost:5173/display`
- Écran nommé : `http://localhost:5173/display?device=branch-paris`
- Administration : `http://localhost:5173/login`

Le serveur Vite relaie `/api` et `/uploads` vers le port 3000.

### 3. Configuration initiale

1. Se connecter sur `/login`.
2. Ouvrir **Layouts**, choisir un modèle ou créer une disposition personnalisée avec ses zones.
   Les modèles intégrés sont en lecture seule ; utiliser **Duplicate** pour les modifier.
3. Ouvrir **Displays**, créer un écran (clé, nom, emplacement, disposition), puis ouvrir son URL sur l'écran physique.
4. Sélectionner l'écran et renseigner **Service settings** : lieu de la météo, station de métro, fuseau horaire et langue.
   Cliquer sur **Load lines**, cocher les lignes de métro/RER à afficher, puis enregistrer. Aucune sélection signifie toutes les lignes.
5. Ajouter des médias dans chaque zone, les réordonner, régler la durée des images, puis cliquer sur **Save zone**.
6. Les écrans appliquent les changements sous 60 secondes.

## Données en temps réel

### Météo

Open-Meteo est le fournisseur par défaut et ne nécessite aucune clé. Le lieu par défaut est Paris (`48.8566, 2.3522`). Modifier la valeur globale avec `WEATHER_LAT` / `WEATHER_LON`, ou définir un lieu par écran dans **Displays → Service settings**.

Fournisseurs :

- `WEATHER_PROVIDER=open-meteo` : par défaut, sans clé.
- `WEATHER_PROVIDER=qweather` avec `QWEATHER_KEY` : facultatif.
- `WEATHER_PROVIDER=demo` : valeurs de démonstration fixes.

### Métro et RER

Le service utilise l'API officielle PRIM Navitia d'Île-de-France Mobilités :

1. Créer un compte gratuit sur <https://prim.iledefrance-mobilites.fr>.
2. Créer une application et l'abonner à l'API Navitia.
3. Copier la clé API dans `backend/.env` : `PRIM_API_KEY=...`.
4. Définir `TRANSIT_STOP_AREA` avec un nom de station (par exemple `Gare de Lyon`) ou un identifiant stop area (par exemple `stop_area:IDFM:71364`).
5. Redémarrer le backend.

Le backend envoie l'en-tête `apikey: <token>`, met les départs en cache pendant 4 minutes et limite chaque requête à 5 secondes. Le quota par défaut est d'environ 5 requêtes/seconde et 1 000 requêtes/jour. Sans clé, la zone services affiche des départs de démonstration avec le badge `DEMO`. En cas d'échec du fournisseur, l'écran revient aux données de démonstration et conserve le dernier affichage exploitable.

Les réglages par écran remplacent les valeurs globales. Chaque écran peut utiliser une station, une sélection de lignes, un fuseau horaire et une langue différents.

## Configuration

Backend (`backend/.env`) :

| Variable | Obligatoire | Description |
| --- | --- | --- |
| `ADMIN_USERNAME` | oui | Identifiant administrateur ; `admin` par défaut |
| `ADMIN_PASSWORD` | oui | Mot de passe réel ; les valeurs d'exemple et `:` sont refusés |
| `PORT` | non | Port de l'API ; `3000` par défaut |
| `NODE_ENV` | non | `development` ou `production` |
| `WEATHER_PROVIDER` | non | `open-meteo` (défaut), `qweather`, `demo` |
| `WEATHER_LAT` / `WEATHER_LON` | non | Coordonnées par défaut ; Paris |
| `WEATHER_LOCATION` | non | Libellé affiché à l'écran ; `Paris, France` |
| `WEATHER_CACHE_TTL_MS` | non | Durée du cache météo ; 10 minutes |
| `QWEATHER_KEY` | non | Nécessaire uniquement pour `qweather` |
| `TRANSIT_PROVIDER` | non | `prim` (défaut) ou `demo` |
| `PRIM_API_KEY` | non | Jeton PRIM ; vide signifie métro de démonstration |
| `TRANSIT_STOP_AREA` | non | Nom de station ou `stop_area:IDFM:<id>` ; `Gare de Lyon` |
| `TRANSIT_STATION_NAME` | non | Libellé facultatif si un identifiant brut est utilisé |
| `TRANSIT_LINES` | non | Filtre par défaut, par exemple `1,14,A` |
| `TRANSIT_MAX_LINES` | non | Nombre maximal de lignes ; `3` par défaut |
| `TRANSIT_CACHE_TTL_MS` | non | Durée du cache des départs ; 4 minutes |
| `CORS_ORIGIN` | non | Origines autorisées, séparées par des virgules, ou `*` |
| `DB_PATH` | non | Chemin SQLite ; utile pour les tests et les volumes |
| `UPLOAD_DIR` | non | Dossier des médias ; utile pour les tests et les volumes |

Frontend (`frontend/.env.production`) :

| Variable | Valeur par défaut | Description |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `/api` | Chemin de base de l'API |
| `VITE_UPLOADS_BASE_URL` | vide | Origine des médias ; vide signifie même origine |

Les deux valeurs sont relatives par défaut : changer le domaine du client ne nécessite pas de reconstruire le frontend.

## Tests et compilation

```powershell
cd backend
npm test                 # base de données et dossier d'upload temporaires

cd ../frontend
npm run build            # bundle de production dans frontend/dist
```

La suite API couvre la validation des uploads, l'authentification, le contrat d'affichage, les listes de lecture, les appareils, les réglages de services, la découverte des lignes, les dispositions personnalisées et les annonces. La suite fournisseurs couvre la normalisation Open-Meteo/QWeather, l'heure de Paris, la résolution des stations et le repli PRIM.

## Déploiement

Pour un déploiement local par client avec Nginx, systemd et SQLite, voir [docs/deployment.md](docs/deployment.md) et [deploy/nginx.conf.example](deploy/nginx.conf.example).

En résumé :

1. Compiler le frontend avec `npm run build`.
2. Servir `frontend/dist` avec Nginx et relayer `/api` et `/uploads` vers Node.
3. Exécuter le backend avec systemd ; garder `backend/.env` hors du dépôt.
4. Sauvegarder ensemble `backend/database.sqlite` et `backend/uploads/`.

## Documentation

- [Manuel chinois](docs/智慧企业信息展示系统_操作手册_V2.0.docx) / [PDF](docs/智慧企业信息展示系统_操作手册_V2.0.pdf)
- [Manuel anglais](docs/Smart-Screen_Operator-Manual_V2.0_en.docx) / [PDF](docs/Smart-Screen_Operator-Manual_V2.0_en.pdf)
- [API de données](docs/data-apis.md)
- [Guide de déploiement](docs/deployment.md)
- [Backlog](docs/BACKLOG.md) — évolutions futures, sans dates
- [Index de la documentation](docs/README.md)

## Structure du projet

```text
smart-screen/
├── backend/
│   ├── config.js              # validation des variables d'environnement
│   ├── db.js                  # connexion SQLite et migrations
│   ├── migrations/            # migrations SQL ordonnées
│   ├── lib/                   # uploads, affichage, dispositions, météo, transports, annonces
│   ├── middleware/            # authentification et erreurs
│   ├── routes/                # contenus, publicités, données, écrans, dispositions, zones, annonces
│   ├── scripts/seed.js        # données de démonstration
│   ├── test/                  # tests API et fournisseurs
│   └── app.js                 # application Express et arrêt propre
├── frontend/
│   ├── src/components/        # MediaZone, ServiceScreen, annonces, éditeur de dispositions
│   ├── src/views/             # Display, Admin, Login
│   ├── src/styles/theme.css   # thème clair « studio »
│   ├── src/i18n.js            # cinq langues d'affichage
│   ├── public/sw.js           # cache hors ligne des médias et ressources
│   └── vite.config.js
├── deploy/                    # exemples Nginx et systemd
├── docs/                      # manuels, API, déploiement, backlog
└── README.md
```

## Sécurité

- Définir un `ADMIN_PASSWORD` unique pour chaque client et ne jamais versionner `backend/.env`.
- Activer HTTPS dans Nginx si l'instance est accessible hors du réseau local.
- Les fichiers uploadés reçoivent un nom UUID et sont contrôlés par extension, type MIME déclaré et signature binaire.
- Cette version ne propose qu'un seul compte administrateur, sans rôles ni journal d'audit. Voir le [backlog](docs/BACKLOG.md).

## Licence

Projet interne. Ajouter une licence avant toute diffusion hors de l'organisation.
