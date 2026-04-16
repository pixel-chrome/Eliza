const { exec } = require('child_process');
const path = require('path');

// Contrôleur pour gérer la logique liée aux repositories GitHub

exports.analyzeRepo = (req, res) => {
    const repoUrl = req.body.repo_url;

    if (!repoUrl) {
        return res.status(400).json({ error: "L'URL du repository est manquante." });
    }

    console.log(`\n[INFO] URL du Repository reçue dans Node.js : ${repoUrl}`);

    // Chemin vers votre script Python
    // Dans le container Docker, il sera placé dans le dossier /usr/src/app/ai_engine/
    const pythonScriptPath = path.resolve(__dirname, '../../ai_engine/DataIngestor.py');

    console.log(`[INFO] Lancement du script : python3 ${pythonScriptPath} "${repoUrl}"`);

    // On exécute le script Python en spécifiant le bon dossier de travail (/usr/src/app)
    exec(`python3 ${pythonScriptPath} "${repoUrl}"`, { cwd: '/usr/src/app' }, (error, stdout, stderr) => {
        if (error) {
            console.error(`[ERREUR PYTHON] ${error.message}`);
            return res.status(500).json({ 
                error: "Erreur lors de l'analyse Python.",
                details: error.message 
            });
        }
        
        console.log(`[PYTHON OUTPUT] ${stdout}`);
        
        let pythonData = {};
        try {
            // On essaie de transformer la réponse texte du Python en objet JSON
            pythonData = JSON.parse(stdout);
        } catch(e) {
            pythonData = { output: stdout.trim() };
        }

        // On renvoie le résultat de Python au Front-End
        return res.status(200).json({
            status: 'success',
            message: `> ANALYSE THERMIQUE TERMINÉE : Le script DataIngestor.py a reçu ${repoUrl}`,
            python_response: pythonData
        });
    });
};