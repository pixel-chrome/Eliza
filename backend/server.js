const express = require('express');
const cors = require('cors');
const repoRoutes = require('./routes/repoRoutes');

const app = express();
// J'ai changé le port de 3000 à 3001
const PORT = process.env.PORT || 3001;

// Middleware
app.use(cors()); // Autoriser les requêtes depuis le frontend (CORS)
app.use(express.json()); // Permettre d'analyser le corps des requêtes en JSON

// Définition des routes
app.use('/api', repoRoutes);

// Démarrage du serveur
app.listen(PORT, () => {
    console.log(`[SERVEUR] Le serveur Node.js écoute sur http://localhost:${PORT}`);
});