"""
╔══════════════════════════════════════════════════════════════╗
║           BOT DISCORD - ONBOARDING & COMPTEUR                ║
║  Fonctions : Reaction Role + Compteur de membres dynamique   ║
╚══════════════════════════════════════════════════════════════╝

Dépendances : pip install discord.py
"""

import discord
from discord.ext import tasks

# ─────────────────────────────────────────────
#   ⚙️  SECTION DE CONFIGURATION  ←  REMPLIR ICI
# ─────────────────────────────────────────────

TOKEN = "MTQ3OTI2MjE0NDUyNzcyODY5MQ.GiG8z9.Lv26Nr6EGeGQckTiis60QMRd0n7XKppZqf2kC8"  # Token du bot (Portail développeur Discord)
ID_SALON_BIENVENUE = 1479272796097085672    # ID du salon texte où envoyer le message de bienvenue
ID_ROLE_ACCES = 1479275284585775206        # ID du rôle à donner quand l'utilisateur clique ✅
ID_SALON_COMPTEUR = 1479276602411057212     # ID du salon vocal qui affiche le compteur de membres

EMOJI_REACTION = "✅"                      # Emoji utilisé pour le reaction role
PREFIXE_COMPTEUR = "Membres : "           # Texte affiché avant le nombre (ex: "Membres : 150")

# ─────────────────────────────────────────────────────────────
#   FIN DE LA CONFIGURATION — ne pas modifier en dessous
#   sauf si vous savez ce que vous faites 😉
# ─────────────────────────────────────────────────────────────

# Stocke l'ID du message de bienvenue pour identifier les réactions
id_message_bienvenue: int | None = None

# ── Intents ──────────────────────────────────────────────────
# On active uniquement les intents nécessaires pour rester
# conforme aux exigences de Discord (vérifiez aussi dans le
# portail développeur → onglet "Bot" → Privileged Gateway Intents)
intents = discord.Intents.default()
intents.members = True           # Nécessaire pour on_member_join / on_member_remove
intents.message_content = True   # Nécessaire pour lire le contenu des messages
intents.reactions = True         # Nécessaire pour on_raw_reaction_add

bot = discord.Client(intents=intents)


# ════════════════════════════════════════════════════════════
#  ÉVÉNEMENT : Bot prêt
# ════════════════════════════════════════════════════════════
@bot.event
async def on_ready():
    """Déclenché quand le bot est connecté et opérationnel."""
    global id_message_bienvenue

    print(f"✅ Connecté en tant que {bot.user} (ID : {bot.user.id})")
    print("─" * 45)

    # ── Envoi du message de bienvenue ────────────────────────
    salon_bienvenue = bot.get_channel(ID_SALON_BIENVENUE)

    if salon_bienvenue is None:
        print("❌ Salon de bienvenue introuvable. Vérifiez ID_SALON_BIENVENUE.")
    else:
        # Supprime les anciens messages du bot pour éviter les doublons
        try:
            async for message in salon_bienvenue.history(limit=20):
                if message.author == bot.user:
                    await message.delete()
        except discord.Forbidden:
            print("⚠️  Impossible de supprimer les anciens messages (permissions insuffisantes).")

        # Construction du message de bienvenue avec un embed
        embed = discord.Embed(
            title="👋 Bienvenue sur le serveur !",
            description=(
                "Nous sommes ravis de vous accueillir parmi nous.\n\n"
                f"Cliquez sur la réaction **{EMOJI_REACTION}** ci-dessous pour "
                "accepter les règles et accéder au reste du serveur."
            ),
            color=discord.Color.green()
        )
        embed.set_footer(text="Cliquez sur la réaction pour obtenir votre accès.")

        try:
            msg = await salon_bienvenue.send(embed=embed)
            await msg.add_reaction(EMOJI_REACTION)
            id_message_bienvenue = msg.id
            print(f"📨 Message de bienvenue envoyé (ID : {msg.id})")
        except discord.Forbidden:
            print("❌ Impossible d'envoyer le message de bienvenue (permissions insuffisantes).")

    # ── Mise à jour initiale du compteur ─────────────────────
    await mettre_a_jour_compteur()

    print("🤖 Bot prêt et opérationnel.")


# ════════════════════════════════════════════════════════════
#  FONCTION UTILITAIRE : Mise à jour du salon compteur
# ════════════════════════════════════════════════════════════
async def mettre_a_jour_compteur():
    """Met à jour le nom du salon vocal avec le nombre de membres."""
    salon_compteur = bot.get_channel(ID_SALON_COMPTEUR)

    if salon_compteur is None:
        print("❌ Salon compteur introuvable. Vérifiez ID_SALON_COMPTEUR.")
        return

    # On récupère le guild (serveur) via le salon
    guild = salon_compteur.guild
    nombre_membres = guild.member_count
    nouveau_nom = f"{PREFIXE_COMPTEUR}{nombre_membres}"

    # On n'envoie la requête que si le nom a vraiment changé
    # (évite les rate limits inutiles de l'API Discord)
    if salon_compteur.name != nouveau_nom:
        try:
            await salon_compteur.edit(name=nouveau_nom)
            print(f"🔄 Compteur mis à jour → {nouveau_nom}")
        except discord.Forbidden:
            print("❌ Impossible de renommer le salon compteur (permissions insuffisantes).")
        except discord.HTTPException as e:
            print(f"⚠️  Erreur HTTP lors du renommage du compteur : {e}")


# ════════════════════════════════════════════════════════════
#  ÉVÉNEMENT : Membre rejoint le serveur
# ════════════════════════════════════════════════════════════
@bot.event
async def on_member_join(member: discord.Member):
    """Déclenché quand un nouveau membre rejoint le serveur."""
    print(f"➕ {member.display_name} a rejoint le serveur.")
    await mettre_a_jour_compteur()


# ════════════════════════════════════════════════════════════
#  ÉVÉNEMENT : Membre quitte le serveur
# ════════════════════════════════════════════════════════════
@bot.event
async def on_member_remove(member: discord.Member):
    """Déclenché quand un membre quitte (ou est expulsé/banni) du serveur."""
    print(f"➖ {member.display_name} a quitté le serveur.")
    await mettre_a_jour_compteur()


# ════════════════════════════════════════════════════════════
#  ÉVÉNEMENT : Réaction ajoutée (Reaction Role)
# ════════════════════════════════════════════════════════════
@bot.event
async def on_raw_reaction_add(payload: discord.RawReactionActionEvent):
    """
    Déclenché quand un utilisateur ajoute une réaction à n'importe quel message.
    On utilise on_raw_reaction_add (et non on_reaction_add) pour ne pas
    manquer les réactions sur des messages hors du cache Discord.
    """
    global id_message_bienvenue

    # Ignore les réactions du bot lui-même
    if payload.user_id == bot.user.id:
        return

    # Vérifie que la réaction concerne bien notre message de bienvenue
    if payload.message_id != id_message_bienvenue:
        return

    # Vérifie que l'emoji est le bon
    if str(payload.emoji) != EMOJI_REACTION:
        return

    # Récupère le guild et le membre
    guild = bot.get_guild(payload.guild_id)
    if guild is None:
        return

    membre = guild.get_member(payload.user_id)
    if membre is None:
        # Le membre n'est peut-être pas dans le cache, on le récupère via l'API
        try:
            membre = await guild.fetch_member(payload.user_id)
        except discord.NotFound:
            print(f"⚠️  Membre ID {payload.user_id} introuvable.")
            return

    # Récupère le rôle à attribuer
    role = guild.get_role(ID_ROLE_ACCES)
    if role is None:
        print("❌ Rôle d'accès introuvable. Vérifiez ID_ROLE_ACCES.")
        return

    # Attribue le rôle si le membre ne l'a pas déjà
    if role not in membre.roles:
        try:
            await membre.add_roles(role, reason="Reaction role : acceptation des règles")
            print(f"🎉 Rôle '{role.name}' attribué à {membre.display_name}.")
        except discord.Forbidden:
            print(f"❌ Impossible d'attribuer le rôle à {membre.display_name} (permissions insuffisantes).")
        except discord.HTTPException as e:
            print(f"⚠️  Erreur HTTP lors de l'attribution du rôle : {e}")


# ════════════════════════════════════════════════════════════
#  LANCEMENT DU BOT
# ════════════════════════════════════════════════════════════
if __name__ == "__main__":
    try:
        bot.run(TOKEN)
    except discord.LoginFailure:
        print("❌ Token invalide. Vérifiez la valeur de TOKEN dans la configuration.")
    except Exception as e:
        print(f"❌ Erreur inattendue au démarrage : {e}")
