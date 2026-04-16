const express = require('express');
const router = express.Router();
const repoController = require('../controllers/repoController');

// Route pour recevoir l'URL du repository
// URL finale : POST /api/repo
router.post('/repo', repoController.analyzeRepo);

module.exports = router;