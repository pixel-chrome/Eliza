import requests
import re


GITHUB_URL_RE = re.compile(
    r"^https://github\.com/[^/\s]+/[^/\s]+/?$",
    re.IGNORECASE
)


def check_chat_input(repo_url: str, question: str) -> dict:
    """
    Retour standard:
    - Succès: {"ok": True, "status": 200}
    - Erreur: {"ok": False, "status": <http>, "error_code": "...", "message": "..."}
    """

    # 1) Validation locale
    if not isinstance(repo_url, str) or not repo_url.strip():
        return {
            "ok": False,
            "status": 400,
            "error_code": "INVALID_REPO_URL",
            "message": "repo_url est obligatoire",
        }

    if not isinstance(question, str) or not question.strip():
        return {
            "ok": False,
            "status": 400,
            "error_code": "INVALID_QUESTION",
            "message": "question est obligatoire",
        }

    repo_url = repo_url.strip().rstrip("/")
    if not GITHUB_URL_RE.match(repo_url):
        return {
            "ok": False,
            "status": 400,
            "error_code": "INVALID_REPO_URL",
            "message": "URL GitHub invalide (attendu: https://github.com/owner/repo)",
        }

    # 2) Vérification distante
    try:
        resp = requests.get(repo_url, timeout=10, allow_redirects=False)
    except requests.Timeout:
        return {
            "ok": False,
            "status": 504,
            "error_code": "UPSTREAM_TIMEOUT",
            "message": "Timeout reseau vers GitHub",
        }
    except requests.RequestException as e:
        return {
            "ok": False,
            "status": 502,
            "error_code": "UPSTREAM_ERROR",
            "message": f"Erreur reseau: {e}",
        }

    code = resp.status_code

    # 3) Mapping HTTP -> erreur métier
    if 200 <= code < 300:
        return {"ok": True, "status": 200}

    if 300 <= code < 400:
        return {
            "ok": False,
            "status": 400,
            "error_code": "REDIRECT_DETECTED",
            "message": f"Redirection detectee ({code})",
        }

    if code == 401:
        return {
            "ok": False,
            "status": 401,
            "error_code": "UNAUTHORIZED",
            "message": "Authentification requise",
        }

    if code == 403:
        return {
            "ok": False,
            "status": 403,
            "error_code": "REPO_FORBIDDEN",
            "message": "Acces refuse (repo prive ou token manquant)",
        }

    if code == 404:
        return {
            "ok": False,
            "status": 404,
            "error_code": "REPO_NOT_FOUND",
            "message": "Repository introuvable",
        }

    if code == 429:
        return {
            "ok": False,
            "status": 429,
            "error_code": "RATE_LIMIT",
            "message": "Trop de requetes GitHub (rate limit)",
        }

    if 400 <= code < 500:
        return {
            "ok": False,
            "status": 400,
            "error_code": "CLIENT_ERROR",
            "message": f"Erreur client HTTP {code}",
        }

    if 500 <= code < 600:
        return {
            "ok": False,
            "status": 502,
            "error_code": "UPSTREAM_5XX",
            "message": f"Erreur serveur distant HTTP {code}",
        }

    return {
        "ok": False,
        "status": 500,
        "error_code": "UNKNOWN_HTTP_STATUS",
        "message": f"Code HTTP inattendu: {code}",
    }


def handle_chat(repo_url: str, question: str) -> dict:
    """
    Endpoint logique simplifiée.
    """
    check = check_chat_input(repo_url, question)
    if not check["ok"]:
        return {
            "status": check["status"],
            "error_code": check["error_code"],
            "message": check["message"],
        }

    # Stub Tâche 1: la vraie logique viendra après (listing fichiers + call_ai)
    return {
        "status": 200,
        "answer": "Contrat backend valide. Logique IA a brancher ensuite."
    }


print(handle_chat("https://github.com/archlinuxcn/repo", "test"))