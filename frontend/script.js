document.addEventListener('DOMContentLoaded', () => {
    // Éléments du DOM
    const repoInput = document.getElementById('repo-url');
    const submitRepoBtn = document.getElementById('submit-repo-btn');
    const repoStatus = document.getElementById('repo-status');
    
    const chatWindow = document.getElementById('chat-window');
    const chatInput = document.getElementById('chat-input');
    const sendMsgBtn = document.getElementById('send-msg-btn');

    // --- Gestion de la soumission du lien GitHub ---
    submitRepoBtn.addEventListener('click', async () => {
        const url = repoInput.value.trim();
        if (!url) {
            repoStatus.textContent = "Veuillez entrer un lien valide.";
            repoStatus.style.color = "red";
            return;
        }

        // Simuler le traitement du repository
        repoStatus.textContent = "> INITIALISATION DE LA CONNEXION AU SERVEUR...";
        repoStatus.style.color = "#00f3ff";
        
        try {
            // ENVOI DE L'URL AU SERVEUR NODE.JS (sur le nouveau port 3001)
            const response = await fetch('http://localhost:3001/api/repo', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ repo_url: url })
            });

            if (response.ok) {
                const data = await response.json();
                
                repoStatus.textContent = "> REPOSITORY SYNCHRONISÉ. ACCÈS AUTORISÉ.";
                repoStatus.style.color = "#00ffaa";
                
                // On affiche le message renvoyé par le backend
                addMessageToChat(data.message || "Système connecté au répo. Sur quel module souhaitez-vous lancer le scan ?", 'ai');
            } else {
                throw new Error("Erreur de l'API Node.js.");
            }
        } catch (error) {
            console.error("Erreur Fetch:", error);
            repoStatus.textContent = "> ERREUR : CONNEXION AU SERVEUR IMPOSSIBLE.";
            repoStatus.style.color = "#ff3333";
            addMessageToChat("Le serveur API Node.js semble éteint sur le port 3000.", 'ai');
        }
    });

    // --- Gestion du Chat ---
    
    // Auto-ajustement de la taille du textarea
    chatInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = (this.scrollHeight < 100 ? this.scrollHeight : 100) + 'px';
    });

    // Envoyer via le bouton
    sendMsgBtn.addEventListener('click', handleSendMessage);

    // Envoyer avec 'Entrée' (sans Maj)
    chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    });

    function handleSendMessage() {
        const text = chatInput.value.trim();
        if (!text) return;

        // 1. Ajouter le message de l'utilisateur
        addMessageToChat(text, 'user');
        
        // Réinitialiser l'input
        chatInput.value = '';
        chatInput.style.height = 'auto';

        // 2. Simuler la réponse de l'IA (A remplacer par un appel API réel)
        showTypingIndicator();
        setTimeout(() => {
            removeTypingIndicator();
            addMessageToChat("Ceci est une réponse simulée de l'IA concernant votre message: " + text, 'ai');
        }, 1000);
    }

    function addMessageToChat(text, sender) {
        const msgDiv = document.createElement('div');
        msgDiv.classList.add('message');
        msgDiv.classList.add(sender === 'user' ? 'user-message' : 'ai-message');
        
        const textP = document.createElement('p');
        textP.textContent = text;
        msgDiv.appendChild(textP);

        chatWindow.appendChild(msgDiv);
        scrollToBottom();
    }

    function showTypingIndicator() {
        const indicator = document.createElement('div');
        indicator.classList.add('message', 'ai-message');
        indicator.id = 'typing-indicator';
        indicator.innerHTML = '<p><em>L\'IA écrit...</em></p>';
        chatWindow.appendChild(indicator);
        scrollToBottom();
    }

    function removeTypingIndicator() {
        const indicator = document.getElementById('typing-indicator');
        if (indicator) {
            indicator.remove();
        }
    }

    function scrollToBottom() {
        chatWindow.scrollTop = chatWindow.scrollHeight;
    }
});