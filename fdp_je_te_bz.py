import requests
import re


GITHUB_URL_RE = re.compile(
    r"^https://github\.com/[^/\s]+/[^/\s]+/?$",
    re.IGNORECASE
)


def check_chat_input(repo_url: str, question: str) -> dict:
    """Verifie la validité de l'input pour le chat (repo_url + question)
        et la disponibilité du repo GitHub en question.
    
    Args:
        - repo_url: URL du repo github
        - question: question posée par le user
        
    Returns:
        - Succès: {"status": 200, "answer": "..."}
        - Erreur: {"status": <http>, "error_code": "...", "message": "..."}
    """

    # 1) Validation locale
    if not isinstance(repo_url, str) or not repo_url.strip():
        return {
            "status": 400,
            "error_code": "INVALID_REPO_URL",
            "message": "repo_url est obligatoire",
        }

    if not isinstance(question, str) or not question.strip():
        return {
            "status": 400,
            "error_code": "INVALID_QUESTION",
            "message": "question est obligatoire",
        }

    repo_url = repo_url.strip().rstrip("/")
    if not GITHUB_URL_RE.match(repo_url):
        return {
            "status": 400,
            "error_code": "INVALID_REPO_URL",
            "message": "URL GitHub invalide (attendu: https://github.com/owner/repo)",
        }

    # 2) Vérification distante
    try:
        resp = requests.get(repo_url, timeout=10, allow_redirects=False)
    except requests.Timeout:
        return {
            "status": 504,
            "error_code": "UPSTREAM_TIMEOUT",
            "message": "Timeout reseau vers GitHub",
        }
    except requests.RequestException as e:
        return {
            "status": 502,
            "error_code": "UPSTREAM_ERROR",
            "message": f"Erreur reseau: {e}",
        }

    code = resp.status_code

    # 3) Mapping HTTP
    if 200 <= code < 300:
        return {
            "status": 200,
            "answer": "Contrat backend valide. Logique IA a brancher ensuite.",
        }

    if 300 <= code < 400:
        return {
            "status": 400,
            "error_code": "REDIRECT_DETECTED",
            "message": f"Redirection detectee ({code})",
        }

    if code == 401:
        return {
            "status": 401,
            "error_code": "UNAUTHORIZED",
            "message": "Authentification requise",
        }

    if code == 403:
        return {
            "status": 403,
            "error_code": "REPO_FORBIDDEN",
            "message": "Acces refuse (repo prive ou token manquant)",
        }

    if code == 404:
        return {
            "status": 404,
            "error_code": "REPO_NOT_FOUND",
            "message": "Repository introuvable",
        }

    if code == 429:
        return {
            "status": 429,
            "error_code": "RATE_LIMIT",
            "message": "Trop de requetes GitHub (rate limit)",
        }

    if 400 <= code < 500:
        return {
            "status": 400,
            "error_code": "CLIENT_ERROR",
            "message": f"Erreur client HTTP {code}",
        }

    if 500 <= code < 600:
        return {
            "status": 502,
            "error_code": "UPSTREAM_5XX",
            "message": f"Erreur serveur distant HTTP {code}",
        }

    return {
        "status": 500,
        "error_code": "UNKNOWN_HTTP_STATUS",
        "message": f"Code HTTP inattendu: {code}",
    }

# if __name__ == "__main__":
    # print(check_chat_input("https://github.com/archlinuxcn/repo", "test"))


def check_url(url: str) -> bool:
    """Vérifie si une URL est valide (format + accessibilité)

    Args:
        - url (str): URL à vérifier
    
    Returns:
        - bool: True si l'URL est valide et accessible, False sinon
    """
    if not isinstance(url, str) or not url.strip():
        return False

    url = url.strip()
    # print("url:", url)

    if not GITHUB_URL_RE.match(url):
        return False

    try:
        resp = requests.get(url, timeout=10, allow_redirects=False)
        return 200 <= resp.status_code < 300
    except requests.RequestException:
        return False

# print(check_url("https://github.com/arduino/Arduino"))
# print(check_url("htps://github.com/arduino/Arduino"))
# print(check_url("https://github.com/Arduino"))


def parse_github_url(url: str):
    """Extrait owner/repo depuis un url github (https://github.com/arduino/Arduino)

    Args:
        - url (str): url du repo github
    
    Returns:
        - dict: {"owner": "...", "repo": "..."} ou {"error": "..."}
    """
    if not isinstance(url, str) or not url.strip():
        return {"error": "INVALID_URL"}

    normalized_url = url.strip().rstrip("/")

    # Supporte les URLs finissant par ".git".
    if normalized_url.endswith(".git"):
        normalized_url = normalized_url[:-4]

    if not check_url(normalized_url):
        return {"error": "INVALID_URL"}

    liste_parties = normalized_url.split("/")
    return {"owner": liste_parties[-2], "repo": liste_parties[-1]}

if __name__ == "__main__":
    print("1: ", parse_github_url("https://github.com/RobTillaart/Arduino.git"))
    print("2: ", parse_github_url("https://github.eu/RobTillaart/Arduino"))