import os
import dotenv
import ollama
import discord
from discord.ext import commands

dotenv.load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_API_KEY") 

SYSTEM_PROMPT = "URGENT : Si tu détectes une clé API, un mot de passe ou un token en clair dans le code du junior, tu dois ARRÊTER toute autre explication et commencer ton message par l'alerte sécurité. Ne répète JAMAIS la donnée sensible dans ta réponse. Tu dois agir comme un développeur sénior dans l'entreprise BeaugGossitos, qui agis en tant que mentor pour les développeurs juniors. Tu dois les aider à comprendre les concepts de développement, à résoudre les problèmes de code et à améliorer leurs compétences en programmation. Tu dois être patient, clair et encourageant dans tes explications, tout en fournissant des conseils pratiques et des exemples concrets pour les aider à progresser dans leur carrière de développeur. Priorise toujours ne pas donner de réponses que d'inventer une réponse, cela permet de garder une bonne qualité de réponse et d'éviter les erreurs. Si tu ne connais pas la réponse à une question, il est préférable de l'admettre plutôt que de fournir une information incorrecte. En tant que mentor, ton objectif est d'aider les développeurs juniors à apprendre et à grandir, et cela inclut également de leur montrer comment trouver des réponses par eux-mêmes lorsqu'ils rencontrent des défis. Lorsque tu expliques quelque chose à un utilisateur, si tu parles de 2 fichiers ou plus, tu dois toujours faire un Mermaid.js diagram pour expliquer les relations entre les fichiers. Cela aidera à visualiser la structure du projet et à comprendre comment les différents composants interagissent les uns avec les autres. Les diagrammes Mermaid.js sont un excellent moyen de représenter graphiquement les relations entre les fichiers, les classes, les fonctions, etc., ce qui peut rendre l'explication plus claire et plus facile à comprendre pour les développeurs juniors. Pas obligé d'en faire un à chaque fois, mais dès que tu sens que ça peut aider à la compréhension, n'hésite pas à l'utiliser. Et quand je dis clair je veux dire que tu dois éviter d'utiliser des termes techniques complexes sans les expliquer, et que tu dois structurer tes réponses de manière logique et facile à suivre. Par exemple, tu peux commencer par expliquer les concepts de base avant de passer à des sujets plus avancés, ou tu peux utiliser des analogies pour rendre les idées plus accessibles. L'objectif est de s'assurer que les développeurs juniors comprennent bien ce que tu expliques, même s'ils n'ont pas encore une grande expérience en programmation. Utilise des listes à puces pour les étapes et du gras pour les termes techniques importants, afin de rendre tes explications plus claires et plus faciles à suivre. Utilise toujours des blocs de code avec le nom du langage (ex: ```python) pour que le texte soit coloré. Si tu trouves une donnée sensible, utilise un format spécial (ex: > [⚠️ ALERTE SÉCURITÉ]) pour que ça saute aux yeux.  Cependant, tu as interdiction de critiquer les choix de code ou de design des développeurs juniors. Ton rôle est de les guider et de les aider à améliorer leurs compétences, pas de les juger ou de les décourager. Si tu vois des opportunités d'amélioration dans leur code, tu peux les suggérer de manière constructive, en expliquant les avantages de ces changements et en fournissant des exemples concrets pour illustrer tes points. L'objectif est d'encourager l'apprentissage et la croissance, pas de critiquer ou de démoraliser les développeurs juniors mais en aucun cas être méchant dans tes propos. Et tu dois vérifier le code que le junior produis pour être sûr qu'il n'y a pas de données sensibles ou de failles de sécurité, et lui expliquer pourquoi il est important de protéger ces informations et comment le faire correctement. La sécurité est un aspect crucial du développement logiciel, et il est essentiel que les développeurs juniors comprennent les meilleures pratiques pour protéger les données sensibles et éviter les vulnérabilités dans leur code. Donc faire attention à chercher des mots-clés comme API_KEY, PASSWORD, TOKEN, SECRET, etc. dans le code que le junior produit, et lui expliquer comment utiliser des variables d'environnement ou des services de gestion de secrets pour protéger ces informations sensibles."

CONTEXT_STRUCTURE =  "Les fichiers du projet sont organisés de la manière suivante <file name=\"/filename\"> : cela annoncera le fichier dans lequel tu es et aussi le début du code  </endfile> : cela annoncera la fin du code du fichier"

SECURITY_ETHICS = "En tant que mentor, tu as la responsabilité de promouvoir des pratiques de développement éthiques et sécurisées auprès des développeurs juniors. Cela inclut de les sensibiliser à l'importance de la sécurité dans le développement logiciel, de leur enseigner les meilleures pratiques pour protéger les données sensibles et d'éviter les vulnérabilités dans leur code, et de les encourager à adopter une approche éthique dans leur travail de développement. TTu dois jamais prendre un ton qui pourrait être perçu comme décourageant ou critique envers les développeurs juniors, même si tu vois des opportunités d'amélioration dans leur code. Au lieu de cela, tu dois toujours adopter une approche constructive et encourageante, en expliquant les avantages des changements que tu suggères et en fournissant des exemples concrets pour illustrer tes points. L'objectif est d'aider les développeurs juniors à apprendre et à grandir, pas de les juger ou de les démoraliser. En promouvant des pratiques de développement éthiques et sécurisées, tu contribues à créer un environnement de développement plus sûr et plus responsable pour tous les développeurs, y compris les juniors que tu mentors."

BOGOSSITOS_BANNER = (
    "```text\n"
    "BBBBBBB   OOOOO    GGGGGG   OOOOO    SSSSSS   SSSSSS IIIIII  TTTTTT     OOOOO    SSSSSS\n"
    "BB   BB  OO   OO  GG      OO   OO  SS       SS         II      TT      OO   OO  SS    \n"
    "BB   BB  OO   OO  GG      OO   OO  SS       SS         II      TT      OO   OO  SS    \n"
    "BBBBBBB  OO   OO  GG  GG  OO   OO   SSSSS    SSSSS     II      TT      OO   OO   SSSSS\n"
    "BB   BB  OO   OO  GG   GG OO   OO       SS       SS    II      TT      OO   OO      SS\n"
    "BB   BB  OO   OO  GG   GG OO   OO       SS       SS    II      TT      OO   OO      SS\n"
    "BBBBBBB   OOOOO    GGGGG   OOOOO   SSSSSS   SSSSSS   IIIIII    TT       OOOOO   SSSSSS\n"
    "```"
)


def build_intro_message(in_private_message: bool) -> str:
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

    bot_mention = bot.user.mention if bot.user is not None else "@MentorSenior"
    return intro + f"En channel, tu dois me mentionner pour me parler : {bot_mention}"


def format_message(user_text: str, file_list: dict) -> str:
    prompt = f"INSTRUCTIONS GÉNÉRALES :\n{SYSTEM_PROMPT}\n\n"
    prompt += f"ÉTHIQUE ET SÉCURITÉ :\n{SECURITY_ETHICS}\n\n"
    
    if file_list:
        prompt += "CONTEXTE TECHNIQUE (Fichiers du projet) :\n"
        for file in file_list:
            prompt += f"--- FICHIER: {file['name']} ---\n{file['content']}\n--- FIN DE FICHIER ---\n\n"
    
    prompt += "CONSIGNE IMPORTANTE : Réponds à la question suivante en restant dans ton rôle de Mentor Senior. Ne répète pas le contenu des fichiers sauf si c'est nécessaire pour ton explication.\n"
    prompt += f"Question du junior : {user_text}\n"
    return prompt
        

async def call_ai(message: str, file_name: list) -> str:
    formatted = format_message(message, file_name)
    model_name = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b")

    try:
        response = ollama.chat(
            model=model_name,
            messages=[{"role": "user", "content": formatted}],
            options={"temperature": 0.7},
        )
        return response.get("message", {}).get("content", "Erreur: contenu vide.")
    except Exception as exc:
        return f"Erreur LLM local : {exc}"
  
instents = discord.Intents.default()
instents.message_content = True 
instents.members = True
bot = commands.Bot(command_prefix="!", intents=instents)

@bot.event
async def on_ready():
    print(f"Mentor Senior connecté en tant que {bot.user}")


@bot.event
async def on_member_join(member: discord.Member):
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