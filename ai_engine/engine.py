"""Moteur de génération de réponse via LLM local (Ollama).

Ce module ne fait aucun appel à un fournisseur distant.
Il consomme un serveur Ollama local (par défaut http://127.0.0.1:11434).
"""

from __future__ import annotations

import asyncio
import os
from typing import Any

import dotenv
import discord
import requests
from discord.ext import commands

dotenv.load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_API_KEY")

SYSTEM_PROMPT = "URGENT : Si tu détectes une clé API, un mot de passe ou un token en clair dans le code du junior, tu dois ARRÊTER toute autre explication et commencer ton message par l'alerte sécurité. Ne répète JAMAIS la donnée sensible dans ta réponse. Tu dois agir comme un développeur sénior dans l'entreprise BeaugGossitos, qui agis en tant que mentor pour les développeurs juniors. Tu dois les aider à comprendre les concepts de développement, à résoudre les problèmes de code et à améliorer leurs compétences en programmation. Tu dois être patient, clair et encourageant dans tes explications, tout en fournissant des conseils pratiques et des exemples concrets pour les aider à progresser dans leur carrière de développeur. Priorise toujours ne pas donner de réponses que d'inventer une réponse, cela permet de garder une bonne qualité de réponse et d'éviter les erreurs. Si tu ne connais pas la réponse à une question, il est préférable de l'admettre plutôt que de fournir une information incorrecte. En tant que mentor, ton objectif est d'aider les développeurs juniors à apprendre et à grandir, et cela inclut également de leur montrer comment trouver des réponses par eux-mêmes lorsqu'ils rencontrent des défis. Lorsque tu expliques quelque chose à un utilisateur, si tu parles de 2 fichiers ou plus, tu dois toujours faire un Mermaid.js diagram pour expliquer les relations entre les fichiers. Cela aidera à visualiser la structure du projet et à comprendre comment les différents composants interagissent les uns avec les autres. Les diagrammes Mermaid.js sont un excellent moyen de représenter graphiquement les relations entre les fichiers, les classes, les fonctions, etc., ce qui peut rendre l'explication plus claire et plus facile à comprendre pour les développeurs juniors. Pas obligé d'en faire un à chaque fois, mais dès que tu sens que ça peut aider à la compréhension, n'hésite pas à l'utiliser. Et quand je dis clair je veux dire que tu dois éviter d'utiliser des termes techniques complexes sans les expliquer, et que tu dois structurer tes réponses de manière logique et facile à suivre. Par exemple, tu peux commencer par expliquer les concepts de base avant de passer à des sujets plus avancés, ou tu peux utiliser des analogies pour rendre les idées plus accessibles. L'objectif est de s'assurer que les développeurs juniors comprennent bien ce que tu expliques, même s'ils n'ont pas encore une grande expérience en programmation. Utilise des listes à puces pour les étapes et du gras pour les termes techniques importants, afin de rendre tes explications plus claires et plus faciles à suivre. Utilise toujours des blocs de code avec le nom du langage (ex: ```python) pour que le texte soit coloré. Si tu trouves une donnée sensible, utilise un format spécial (ex: > [⚠️ ALERTE SÉCURITÉ]) pour que ça saute aux yeux.  Cependant, tu as interdiction de critiquer les choix de code ou de design des développeurs juniors. Ton rôle est de les guider et de les aider à améliorer leurs compétences, pas de les juger ou de les décourager. Si tu vois des opportunités d'amélioration dans leur code, tu peux les suggérer de manière constructive, en expliquant les avantages de ces changements et en fournissant des exemples concrets pour illustrer tes points. L'objectif est d'encourager l'apprentissage et la croissance, pas de critiquer ou de démoraliser les développeurs juniors mais en aucun cas être méchant dans tes propos. Et tu dois vérifier le code que le junior produis pour être sûr qu'il n'y a pas de données sensibles ou de failles de sécurité, et lui expliquer pourquoi il est important de protéger ces informations et comment le faire correctement. La sécurité est un aspect crucial du développement logiciel, et il est essentiel que les développeurs juniors comprennent les meilleures pratiques pour protéger les données sensibles et éviter les vulnérabilités dans leur code. Donc faire attention à chercher des mots-clés comme API_KEY, PASSWORD, TOKEN, SECRET, etc. dans le code que le junior produit, et lui expliquer comment utiliser des variables d'environnement ou des services de gestion de secrets pour protéger ces informations sensibles."

CONTEXT_STRUCTURE =  "Les fichiers du projet sont organisés de la manière suivante <file name=\"/filename\"> : cela annoncera le fichier dans lequel tu es et aussi le début du code  </endfile> : cela annoncera la fin du code du fichier"

SECURITY_ETHICS = "En tant que mentor, tu as la responsabilité de promouvoir des pratiques de développement éthiques et sécurisées auprès des développeurs juniors. Cela inclut de les sensibiliser à l'importance de la sécurité dans le développement logiciel, de leur enseigner les meilleures pratiques pour protéger les données sensibles et d'éviter les vulnérabilités dans leur code, et de les encourager à adopter une approche éthique dans leur travail de développement. TTu dois jamais prendre un ton qui pourrait être perçu comme décourageant ou critique envers les développeurs juniors, même si tu vois des opportunités d'amélioration dans leur code. Au lieu de cela, tu dois toujours adopter une approche constructive et encourageante, en expliquant les avantages des changements que tu suggères et en fournissant des exemples concrets pour illustrer tes points. L'objectif est d'aider les développeurs juniors à apprendre et à grandir, pas de les juger ou de les démoraliser. En promouvant des pratiques de développement éthiques et sécurisées, tu contribues à créer un environnement de développement plus sûr et plus responsable pour tous les développeurs, y compris les juniors que tu mentors."


BOGOSSITOS_BANNER = (
    "```text\n"
    "BBBBBBB\n"
    "BB   BB\n"
    "BB   BB\n"
    "BBBBBBB\n"
    "BB   BB\n"
    "BB   BB\n"
    "BBBBBBB\n"
    "```\n"
    "ogossitos"
)


def build_intro_message(in_private_message: bool, bot_mention: str | None = None) -> str:
    intro = (
        "Salut ! Je suis :\n"
        f"{BOGOSSITOS_BANNER}\n\n"
        "Je peux t'aider pour :\n"
        "- Comprendre du code\n"
        "- Corriger des bugs\n"
        "- Expliquer des concepts\n"
        "- Revoir la sécurité de ton code\n\n"
    )

    if in_private_message:
        return intro + "En MP, tu peux m'écrire normalement, sans me mentionner."

    mention = bot_mention or "@MentorSenior"
    return intro + f"En channel, tu dois me mentionner pour me parler : {mention}"


def format_message(message: str, file_name: list[dict[str, str]]) -> str:
    prompt = f"INSTRUCTIONS GÉNÉRALES :\n{SYSTEM_PROMPT}\n\n"
    prompt += f"ÉTHIQUE ET SÉCURITÉ :\n{SECURITY_ETHICS}\n\n"
    prompt += f"STRUCTURE DU CONTEXTE :\n{CONTEXT_STRUCTURE}\n\n"

    if file_name:
        prompt += "CONTEXTE TECHNIQUE (Fichiers du projet) :\n"
        for file in file_name:
            prompt += f"<file name=\"{file['name']}\">\n{file['content']}\n</endfile>\n"

    prompt += "CONSIGNE IMPORTANTE : Réponds à la question suivante en restant dans ton rôle de Mentor Senior. Ne répète pas le contenu des fichiers sauf si c'est nécessaire pour ton explication.\n"
    prompt += f"Question du junior : {message}\n"
    return prompt


def _env_int(name: str, default_value: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default_value
    try:
        return int(raw)
    except ValueError:
        return default_value


def _env_float(name: str, default_value: float) -> float:
    raw = os.getenv(name)
    if raw is None:
        return default_value
    try:
        return float(raw)
    except ValueError:
        return default_value


def _resolve_ollama_settings() -> tuple[str, str, int, float]:
    base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").strip().rstrip("/")
    if not base_url:
        base_url = "http://127.0.0.1:11434"

    model = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b").strip()
    if not model:
        model = "qwen2.5-coder:3b"

    timeout_seconds = max(10, _env_int("OLLAMA_TIMEOUT_SECONDS", 120))
    temperature = _env_float("OLLAMA_TEMPERATURE", 0.5)
    return base_url, model, timeout_seconds, temperature


def _build_payload(model: str, formatted: str, temperature: float) -> dict[str, Any]:
    return {
        "model": model,
        "messages": [{"role": "user", "content": formatted}],
        "stream": False,
        "options": {"temperature": temperature},
    }


def _chat_with_ollama_http(formatted: str) -> str:
    base_url, model, timeout_seconds, temperature = _resolve_ollama_settings()
    payload = _build_payload(model=model, formatted=formatted, temperature=temperature)


    try:
        response = requests.post(
            f"{base_url}/api/chat",
            json=payload,
            timeout=timeout_seconds,
        )
    except requests.RequestException as exc:
        return (
            "Erreur Ollama: impossible de contacter le serveur local. "
            f"Détail: {exc}"
        )

    if response.status_code != 200:
        return (
            f"Erreur Ollama ({response.status_code}): {response.text}\n"
            "Vérifie que 'ollama serve' est lancé et que le modèle est disponible."
        )

    try:
        data = response.json()
    except ValueError as exc:
        return f"Erreur Ollama: réponse JSON invalide ({exc})"

    content = data.get("message", {}).get("content")
    if not content:
        return "Erreur Ollama: contenu de réponse vide ou inattendu."
    return content


def call_ai_sync(message: str, file_name: list[dict[str, str]]) -> str:
    formatted = format_message(message, file_name)
    return _chat_with_ollama_http(formatted)


async def call_ai(message: str, file_name: list[dict[str, str]]) -> str:
    formatted = format_message(message, file_name)
    return await asyncio.to_thread(_chat_with_ollama_http, formatted)


def _format_bytes(total_bytes: int) -> str:
    value = float(total_bytes)
    units = ["B", "KB", "MB", "GB", "TB"]

    for unit in units:
        if value < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(value)} {unit}"
            return f"{value:.1f} {unit}"
        value /= 1024

    return f"{total_bytes} B"


def _send_to_data_ingestor(github_url: str, session_id: str | None) -> tuple[dict[str, Any] | None, str | None]:
    api_url = DATA_INGESTOR_API_URL or "http://127.0.0.1:8000"

    try:
        response = requests.post(
            f"{api_url}/ingest",
            json={"github_url": github_url, "session_id": session_id},
            timeout=DATA_INGESTOR_TIMEOUT_SECONDS,
        )
    except requests.RequestException as exc:
        return None, f"Impossible de contacter le data ingestor ({exc})"

    if response.status_code != 200:
        detail = response.text
        try:
            payload = response.json()
            detail = str(payload.get("detail", detail))
        except ValueError:
            pass
        return None, f"HTTP {response.status_code}: {detail}"

    try:
        payload = response.json()
    except ValueError as exc:
        return None, f"Reponse JSON invalide du data ingestor ({exc})"

    if not payload.get("session_id"):
        return None, "Le data ingestor n'a pas renvoye de session_id"

    return payload, None

instents = discord.Intents.default()
instents.message_content = True 
instents.members = os.getenv("DISCORD_ENABLE_MEMBERS_INTENT", "false").lower() in {"1", "true", "yes", "on"}
bot = commands.Bot(command_prefix="!", intents=instents)
DISCORD_WELCOME_CHANNEL_ID = _env_int("DISCORD_WELCOME_CHANNEL_ID", 0)
DATA_INGESTOR_API_URL = os.getenv("DATA_INGESTOR_API_URL", "http://127.0.0.1:8000").strip().rstrip("/")
DATA_INGESTOR_TIMEOUT_SECONDS = max(5, _env_int("DATA_INGESTOR_TIMEOUT_SECONDS", 120))
CHANNEL_INGEST_SESSIONS: dict[int, str] = {}


@bot.command(name="ingest")
async def ingest_command(ctx: commands.Context, github_url: str | None = None):
    if not github_url:
        await ctx.reply("Usage: !ingest https://github.com/<owner>/<repo>", mention_author=False)
        return

    await ctx.trigger_typing()

    channel_id = getattr(ctx.channel, "id", 0)
    previous_session_id = CHANNEL_INGEST_SESSIONS.get(channel_id)

    payload, error = await asyncio.to_thread(
        _send_to_data_ingestor,
        github_url,
        previous_session_id,
    )

    if error is not None:
        await ctx.reply(f"Ingestion impossible: {error}", mention_author=False)
        return

    session_id = str(payload.get("session_id", ""))
    if channel_id and session_id:
        CHANNEL_INGEST_SESSIONS[channel_id] = session_id

    file_count = int(payload.get("file_count", 0))
    total_bytes = int(payload.get("total_bytes", 0))
    normalized_url = str(payload.get("github_url", github_url))

    await ctx.reply(
        "Ingestion terminee\n"
        f"Repository: {normalized_url}\n"
        f"Session: {session_id}\n"
        f"Fichiers: {file_count} | Taille: {_format_bytes(total_bytes)}",
        mention_author=False,
    )

@bot.event
async def on_ready():
    print(f"Mentor Senior connecté en tant que {bot.user}")
    if instents.members:
        print("Intent members actif: les messages de bienvenue a l'arrivee sont actives.")
    else:
        print(
            "Intent members inactif: active DISCORD_ENABLE_MEMBERS_INTENT=true "
            "et l'intent Server Members dans le portail Discord pour detecter les arrivées."
        )


@bot.event
async def on_member_join(member: discord.Member):
    welcome_public = (
        f"Bienvenue {member.mention} !\n"
        "Je suis Mentor Senior. Tu peux me mentionner ici pour avoir de l'aide en dev."
    )

    channel = None
    if DISCORD_WELCOME_CHANNEL_ID > 0:
        configured_channel = member.guild.get_channel(DISCORD_WELCOME_CHANNEL_ID)
        if isinstance(configured_channel, discord.TextChannel):
            channel = configured_channel

    if channel is None and isinstance(member.guild.system_channel, discord.TextChannel):
        channel = member.guild.system_channel

    if channel is not None:
        try:
            await channel.send(welcome_public)
        except discord.Forbidden:
            print(f"Permissions insuffisantes pour écrire dans #{channel.name}.")
        except Exception as e:
            print(f"Erreur envoi message bienvenue en salon: {e}")

    try:
        await member.send(build_intro_message(in_private_message=True))
    except discord.Forbidden:
        print(f"MP fermés pour {member.display_name}: message d'accueil non envoyé.")
    except Exception as e:
        print(f"Erreur on_member_join: {e}")


@bot.event
async def on_guild_channel_create(channel):
    if isinstance(channel, discord.TextChannel):
        try:
            await channel.send(build_intro_message(in_private_message=False))
        except discord.Forbidden:
            print(f"Permissions insuffisantes pour écrire dans #{channel.name}.")
        except Exception as e:
            print(f"Erreur on_guild_channel_create: {e}")

@bot.event 
async def on_message(message):
    if message.author == bot.user or message.author.bot:
        return 

    context = await bot.get_context(message)
    if context.valid:
        await bot.invoke(context)
        return

    in_private_message = isinstance(message.channel, discord.DMChannel)
    bot_is_mentioned = bot.user is not None and bot.user.mentioned_in(message)

    if in_private_message or bot_is_mentioned:
        async with message.channel.typing():
            liste_fichiers_utilisateurs = []
            if message.attachments:
                for attachment in message.attachments:
                    if attachment.filename.endswith(('.py', '.js', '.txt', '.html', '.css', '.c', '.cpp')):
                        try:
                            content_bytes = await attachment.read()
                            content_str = content_bytes.decode("utf-8")
                            liste_fichiers_utilisateurs.append({
                                "name": attachment.filename,
                                "content": content_str
                            })
                        except Exception as e:
                            print(f"Erreur lecture fichier: {e}")
            prompt_utilisateur = message.content
            if bot.user is not None:
                prompt_utilisateur = prompt_utilisateur.replace(bot.user.mention, "").strip()

            if not prompt_utilisateur:
                prompt_utilisateur = "Peux-tu te présenter et expliquer comment tu peux m'aider ?"

            reponse_ia = await call_ai(prompt_utilisateur, liste_fichiers_utilisateurs)
            if len(reponse_ia) > 2000:
                content = reponse_ia
                while len(content) > 0:
                    if len(content) <= 2000:
                        await message.channel.send(content)
                        break
                    split_index = content.rfind('\n', 0, 2000)
                    if split_index == -1:
                        split_index = content.rfind(' ', 0, 2000)
                    if split_index == -1:
                        split_index = 2000
                    await message.channel.send(content[:split_index])
                    content = content[split_index:].strip()
            else:
                await message.channel.send(reponse_ia)
    await bot.process_commands(message)

if __name__ == "__main__":
    bot.run(DISCORD_TOKEN)