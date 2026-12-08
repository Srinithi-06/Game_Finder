
import html


# ==========================================
# MOOD-BASED GAME RECOMMENDATION DATABASE
# ==========================================

MOOD_GAMES = {

    "😴 Relaxed": [
        {
            "name": "Ludo",
            "description": "A simple, casual board game where players roll dice and move their tokens around the board.",
            "reason": "Its familiar rules make it a comfortable choice for a casual gaming session."
        },
        {
            "name": "Snakes and Ladders",
            "description": "A classic board game involving dice, ladders and snakes.",
            "reason": "Its straightforward gameplay makes it easy to enjoy without complicated strategies."
        },
        {
            "name": "Tambola",
            "description": "A number-based game where players mark numbers on their tickets as they are announced.",
            "reason": "It offers a relaxed number-matching experience, especially in a group."
        }
    ],

    "⚡ Energetic": [
        {
            "name": "UNO",
            "description": "A fast-paced card game based on matching colors, numbers and special cards.",
            "reason": "Quick turns and changing gameplay keep everyone engaged."
        },
        {
            "name": "Jenga",
            "description": "A physical skill game where players remove wooden blocks from a tower.",
            "reason": "Every move creates suspense and excitement."
        },
        {
            "name": "Carrom",
            "description": "A tabletop game where players use a striker to pocket coins.",
            "reason": "It combines quick decisions with active gameplay."
        }
    ],

    "🧠 Thoughtful": [
        {
            "name": "Chess",
            "description": "A strategy game in which players move pieces to checkmate the opponent.",
            "reason": "It involves planning, logical thinking and anticipating your opponent's moves."
        },
        {
            "name": "Rummy",
            "description": "A card game involving sets, sequences and strategic card selection.",
            "reason": "Players need to think carefully about the cards they collect and discard."
        },
        {
            "name": "Carrom",
            "description": "A tabletop game involving a striker and coins.",
            "reason": "Players need to plan their shots and control their aim."
        }
    ],

    "😂 Fun & Social": [
        {
            "name": "UNO",
            "description": "A colorful card game with matching rules and special action cards.",
            "reason": "Its simple rules and unexpected turns make it entertaining with friends."
        },
        {
            "name": "Tambola",
            "description": "A group number game played using tickets and announced numbers.",
            "reason": "It is designed around shared participation and excitement."
        },
        {
            "name": "Business",
            "description": "A board game involving buying, selling and managing properties or money.",
            "reason": "It creates opportunities for interaction, negotiation and friendly competition."
        }
    ],

    "🏆 Competitive": [
        {
            "name": "Chess",
            "description": "A strategic board game where players try to checkmate their opponent.",
            "reason": "It rewards careful planning and competitive thinking."
        },
        {
            "name": "Carrom",
            "description": "A tabletop game where players compete to pocket coins using a striker.",
            "reason": "Players compete through precision, aiming and tactical shots."
        },
        {
            "name": "Rummy",
            "description": "A card game involving sequences and sets.",
            "reason": "It combines strategy, observation and decision-making."
        }
    ],

    "👨‍👩‍👧‍👦 Family Time": [
        {
            "name": "Ludo",
            "description": "A classic dice-based board game with colored tokens.",
            "reason": "Its easy-to-understand rules make it a familiar family game."
        },
        {
            "name": "Snakes and Ladders",
            "description": "A classic game of moving across a numbered board using dice.",
            "reason": "Its simple gameplay is accessible to a wide range of players."
        },
        {
            "name": "Tambola",
            "description": "A group game where players mark announced numbers on tickets.",
            "reason": "It encourages everyone to participate together."
        }
    ]
}


# ==========================================
# RECOMMEND GAMES BASED ON MOOD
# ==========================================

def recommend_by_mood(mood):

    if mood not in MOOD_GAMES:
        return """
        <div class="empty-result">
            <h2>🎮 Choose your mood</h2>
            <p>Select a mood to discover your games.</p>
        </div>
        """

    games = MOOD_GAMES[mood]

    cards = ""

    for index, game in enumerate(games, start=1):

        name = html.escape(game["name"])
        description = html.escape(game["description"])
        reason = html.escape(game["reason"])

        cards += f"""
        <div class="mood-game-card">

            <div class="mood-game-number">
                GAME MATCH #{index}
            </div>

            <h2 class="mood-game-name">
                {name}
            </h2>

            <p class="mood-game-description">
                {description}
            </p>

            <div class="mood-game-reason">
                <strong>WHY THIS MATCHES YOUR MOOD</strong>
                <p>{reason}</p>
            </div>

        </div>
        """

    return f"""
    <div class="mood-result">

        <div class="mood-result-heading">
            🎯 GAMES FOR YOUR MOOD
        </div>

        <p class="mood-result-subtitle">
            Your selected mood: {html.escape(mood)}
        </p>

        <div class="mood-games-list">
            {cards}
        </div>

        <div class="mood-result-footer">
            MADE FOR YOUR GAMING VIBE ❤️
        </div>

    </div>
    """
