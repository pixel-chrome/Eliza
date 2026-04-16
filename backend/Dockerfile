FROM node:20-alpine

# Installer Python et pip pour que le module Node.js puisse exécuter le script Python
RUN apk add --no-cache python3 py3-pip

# Créer le répertoire de l'application (Dossier parent pour inclure ai_engine et backend)
WORKDIR /usr/src/app

# Copier les fichiers de dépendances de Node.js
COPY backend/package*.json ./backend/

# Installer les dépendances (dans le dossier backend)
RUN cd backend && npm install

# Copier le reste du code source
COPY backend/ ./backend/
COPY ai_engine/ ./ai_engine/

# Exposer le port de l'API
EXPOSE 3001

# Démarrer le serveur (en se plaçant dans backend)
WORKDIR /usr/src/app/backend
CMD ["npm", "start"]