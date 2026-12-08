
import gradio as gr
import re
import html
import os

from rag_pipeline import find_game
from mood_recommender import recommend_by_mood

# ==========================================
# 1. FORMAT THE GAME RECOMMENDATION
# ==========================================

def recommend_game(description):

    if not description or not description.strip():
        return """
        <div class="empty-result">
            <div class="empty-icon">🎮</div>
            <h2>Waiting for your game...</h2>
            <p>Describe the game you remember and let Find & Play discover it!</p>
        </div>
        """

    try:
        answer = find_game(description.strip())

        # Extract information from the RAG response
        game_match = re.search(
            r"Likely Game\s*:\s*(.*?)(?=\s*Explanation\s*:|\s*Why it matches\s*:|\s*Confidence\s*:|$)",
            answer,
            re.IGNORECASE | re.DOTALL
        )

        explanation_match = re.search(
            r"Explanation\s*:\s*(.*?)(?=\s*Why it matches\s*:|\s*Confidence\s*:|$)",
            answer,
            re.IGNORECASE | re.DOTALL
        )

        reason_match = re.search(
            r"Why it matches\s*:\s*(.*?)(?=\s*Confidence\s*:|$)",
            answer,
            re.IGNORECASE | re.DOTALL
        )

        confidence_match = re.search(
            r"Confidence\s*:\s*(.*?)(?=$)",
            answer,
            re.IGNORECASE | re.DOTALL
        )

        # Extract and clean values
        game_name = (
            game_match.group(1).strip()
            if game_match else "Game Found"
        )

        explanation = (
            explanation_match.group(1).strip()
            if explanation_match else "No explanation available."
        )

        reason = (
            reason_match.group(1).strip()
            if reason_match else "Your description matches this game."
        )

        confidence = (
            confidence_match.group(1).strip()
            if confidence_match else "Not specified"
        )

        # Remove unwanted Markdown formatting
        game_name = re.sub(r"[*#`]", "", game_name).strip()
        explanation = re.sub(r"[*#`]", "", explanation).strip()
        reason = re.sub(r"[*#`]", "", reason).strip()
        confidence = re.sub(r"[*#`]", "", confidence).strip()

        # Escape text before inserting into HTML
        game_name = html.escape(game_name)
        explanation = html.escape(explanation)
        reason = html.escape(reason)
        confidence = html.escape(confidence)

        # Create a separate discovery card
        result_html = f"""
        <div class="discovery-card">

            <div class="match-label">
                <span class="match-dot"></span>
                GAME MATCH FOUND
            </div>

            <div class="game-icon">
                🏆
            </div>

            <div class="game-name">
                {game_name.upper()}
            </div>

            <div class="game-underline"></div>

            <div class="confidence-badge">
                ✦ {confidence.upper()} CONFIDENCE
            </div>

            <div class="result-divider"></div>

            <div class="detail-section">

                <div class="detail-heading">
                    📖 ABOUT THIS GAME
                </div>

                <p>{explanation}</p>

            </div>

            <div class="detail-section">

                <div class="detail-heading">
                    🎯 WHY THIS MATCHES
                </div>

                <p>{reason}</p>

            </div>

            <div class="result-bottom">
                <span>🎮</span>
                FOUND BY FIND & PLAY AI
            </div>

        </div>
        """

        return result_html

    except Exception as e:

        error_message = html.escape(str(e))

        return f"""
        <div class="error-card">
            <h3>⚠️ Something went wrong</h3>
            <p>{error_message}</p>
        </div>
        """

# ==========================================
# 2. CSS - RED AND BLACK GAMING THEME
# ==========================================

custom_css = """

/* MAIN BACKGROUND */

.gradio-container {
    background:
        radial-gradient(
            circle at 50% 0%,
            rgba(180, 0, 0, 0.18),
            transparent 40%
        ),
        linear-gradient(
            135deg,
            #080808,
            #160909,
            #080808
        ) !important;

    color: #FFFFFF !important;
    font-family: 'Segoe UI', sans-serif !important;
    min-height: 100vh;
}

#main-container {
    max-width: 1050px;
    margin: auto;
    padding: 20px;
}

/* HEADER */

.hero {
    text-align: center;
    padding: 45px 15px 35px;
}

.logo {
    font-size: 48px;
    font-weight: 900;
    letter-spacing: 3px;
    color: #FFFFFF;
    text-shadow: 0 0 20px rgba(255, 30, 30, 0.7);
}

.logo span {
    color: #FF3030;
}

.tagline {
    color: #FF5555;
    letter-spacing: 4px;
    font-size: 12px;
    font-weight: 800;
    margin-top: 12px;
}

.hero-description {
    color: #D6D6D6;
    font-size: 16px;
    line-height: 1.8;
    margin-top: 20px;
}

/* MAIN CARDS */

.game-card {
    background: linear-gradient(145deg, #1B1717, #101010) !important;
    border: 1px solid #512323 !important;
    border-radius: 18px !important;
    padding: 25px !important;
    margin-bottom: 24px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.4);
}

/* SECTION TITLES */

.section-title {
    color: #FFFFFF !important;
    font-size: 22px !important;
    font-weight: 800 !important;
}

.section-description {
    color: #C9C9C9 !important;
    font-size: 14px !important;
    line-height: 1.7;
}

/* TEXTBOX */

#game-input textarea {
    background: #101010 !important;
    color: #FFFFFF !important;
    border: 1px solid #733030 !important;
    border-radius: 12px !important;
    font-size: 15px !important;
    padding: 15px !important;
    opacity: 1 !important;
}

#game-input textarea::placeholder {
    color: #A5A5A5 !important;
    opacity: 1 !important;
}

#game-input textarea:focus {
    border: 1px solid #FF3030 !important;
    box-shadow: 0 0 15px rgba(255, 30, 30, 0.3) !important;
}

/* LABELS */

.gradio-container label,
.gradio-container label span {
    color: #EEEEEE !important;
}

/* FIND BUTTON */

#find-button {
    background: linear-gradient(90deg, #B50909, #F12626) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    min-height: 52px;
    font-size: 16px !important;
    font-weight: 800 !important;
    transition: all 0.25s ease !important;
}

#find-button:hover {
    background: linear-gradient(90deg, #E01818, #FF4141) !important;
    color: #FFFFFF !important;
    box-shadow: 0 0 25px rgba(255, 30, 30, 0.45);
    transform: translateY(-2px);
}

/* CLEAR BUTTON */

#clear-button {
    background: #252020 !important;
    color: #FFFFFF !important;
    border: 1px solid #713333 !important;
    border-radius: 12px !important;
    min-height: 52px;
}

#clear-button:hover {
    background: #512020 !important;
    color: #FFFFFF !important;
}

/* EXAMPLES */

#examples-area {
    background: transparent !important;
}

#examples-area button {
    background: #211818 !important;
    color: #F5F5F5 !important;
    border: 1px solid #704040 !important;
    border-radius: 10px !important;
    opacity: 1 !important;
    transition: all 0.2s ease !important;
}

#examples-area button:hover,
#examples-area button:focus,
#examples-area button:focus-visible,
#examples-area button:active {
    background: #741B1B !important;
    color: #FFFFFF !important;
    border: 1px solid #FF5555 !important;
    opacity: 1 !important;
    box-shadow: 0 0 12px rgba(255, 50, 50, 0.3) !important;
}

#examples-area button *,
#examples-area button:hover *,
#examples-area button:focus *,
#examples-area button:active * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    opacity: 1 !important;
}

#examples-area label,
#examples-area span,
#examples-area p {
    color: #D6D6D6 !important;
}

/* DISCOVERY SECTION */

#result-section {
    scroll-margin-top: 25px;
}

/* RESULT CONTAINER */

#result-panel {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
}

/* GAME DISCOVERY CARD */

.discovery-card {
    background:
        radial-gradient(
            circle at 50% 0%,
            rgba(210, 20, 20, 0.16),
            transparent 45%
        ),
        linear-gradient(145deg, #211616, #101010);

    border: 1px solid #8D2929;
    border-radius: 18px;
    padding: 30px;
    text-align: center;
    box-shadow:
        0 0 25px rgba(220, 20, 20, 0.13),
        inset 0 0 20px rgba(255, 0, 0, 0.025);
    animation: revealCard 0.6s ease;
}

@keyframes revealCard {
    from {
        opacity: 0;
        transform: translateY(18px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* MATCH FOUND */

.match-label {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    color: #FF7777;
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 3px;
    margin-bottom: 18px;
}

.match-dot {
    width: 9px;
    height: 9px;
    background: #FF3333;
    border-radius: 50%;
    box-shadow: 0 0 12px #FF3333;
}

/* GAME ICON */

.game-icon {
    font-size: 45px;
    margin: 8px 0;
    filter: drop-shadow(0 0 12px rgba(255, 50, 50, 0.5));
}

/* GAME NAME - MAIN HIGHLIGHT */

.game-name {
    color: #FF3333 !important;
    font-size: clamp(32px, 6vw, 52px);
    font-weight: 1000;
    letter-spacing: 5px;
    line-height: 1.3;
    margin: 10px 0;
    text-shadow:
        0 0 8px rgba(255, 30, 30, 0.7),
        0 0 25px rgba(255, 30, 30, 0.35);
    overflow-wrap: anywhere;
}

.game-underline {
    width: 100px;
    height: 4px;
    margin: 12px auto 18px;
    border-radius: 5px;
    background: linear-gradient(90deg, transparent, #FF2929, transparent);
}

/* CONFIDENCE */

.confidence-badge {
    display: inline-block;
    background: rgba(180, 20, 20, 0.18);
    border: 1px solid #A63838;
    border-radius: 30px;
    padding: 9px 20px;
    color: #FF8888 !important;
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 1.5px;
}

/* DIVIDER */

.result-divider {
    height: 1px;
    background: linear-gradient(
        90deg,
        transparent,
        #783030,
        transparent
    );
    margin: 28px 0;
}

/* DETAILS */

.detail-section {
    background: rgba(255, 255, 255, 0.025);
    border: 1px solid #382424;
    border-radius: 12px;
    padding: 18px;
    margin-top: 15px;
    text-align: left;
}

.detail-heading {
    color: #FF6666 !important;
    font-size: 14px;
    font-weight: 900;
    letter-spacing: 1.5px;
    margin-bottom: 10px;
}

.detail-section p {
    color: #E7E7E7 !important;
    font-size: 15px;
    line-height: 1.9;
    margin: 0;
}

/* BOTTOM BRANDING */

.result-bottom {
    color: #AFAFAF !important;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 2px;
    margin-top: 25px;
}

.result-bottom span {
    font-size: 18px;
}

/* EMPTY RESULT */

.empty-result {
    text-align: center;
    background: #171212;
    border: 1px dashed #743030;
    border-radius: 15px;
    padding: 35px 20px;
}

.empty-icon {
    font-size: 42px;
}

.empty-result h2 {
    color: #FF5555 !important;
}

.empty-result p {
    color: #CFCFCF !important;
}

/* ERROR */

.error-card {
    background: #261010;
    border: 1px solid #B82E2E;
    border-radius: 12px;
    padding: 20px;
    color: #FFFFFF !important;
}

.error-card h3 {
    color: #FF6666 !important;
}

.error-card p {
    color: #EEEEEE !important;
}

/* FOOTER */

.custom-footer {
    text-align: center;
    padding: 30px 10px;
    color: #BBBBBB !important;
    font-size: 13px;
    line-height: 1.8;
    border-top: 1px solid #392020;
    margin-top: 30px;
}

.custom-footer span {
    color: #FF5555 !important;
    font-weight: bold;
}

footer {
    display: none !important;
}

html {
    scroll-behavior: smooth;
}


/* ==========================================
   MOOD-BASED GAME DISCOVERY
========================================== */

#mood-section {
    scroll-margin-top: 25px;
}

#mood-section .wrap,
#mood-section .form {
    background: transparent !important;
}

/* MOOD OPTIONS - CLEAR TEXT AND DARK BACKGROUND */

#mood-choice {
    background: #101010 !important;
    border: 1px solid #733030 !important;
    border-radius: 12px !important;
    padding: 15px !important;
}

#mood-choice label {
    background: #292020 !important;
    border: 1px solid #704040 !important;
    border-radius: 8px !important;
    padding: 10px 14px !important;
    opacity: 1 !important;
}

#mood-choice label span,
#mood-choice label,
#mood-choice label * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    opacity: 1 !important;
}

#mood-choice label:hover {
    background: #641B1B !important;
    border-color: #FF5555 !important;
}

/* Selected mood */
#mood-choice label:has(input:checked) {
    background: #741B1B !important;
    border: 1px solid #FF4444 !important;
    box-shadow: 0 0 12px rgba(255, 40, 40, 0.3);
}

#mood-button {
    background: linear-gradient(90deg, #B50909, #F12626) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    min-height: 50px;
    font-size: 16px !important;
    font-weight: 800 !important;
    transition: all 0.25s ease !important;
}

#mood-button:hover {
    background: linear-gradient(90deg, #E01818, #FF4141) !important;
    box-shadow: 0 0 22px rgba(255, 30, 30, 0.4);
    transform: translateY(-2px);
}

#mood-result {
    background: transparent !important;
    border: none !important;
}

.mood-result {
    background: linear-gradient(145deg, #211616, #101010);
    border: 1px solid #8D2929;
    border-radius: 18px;
    padding: 25px;
    color: #FFFFFF;
    animation: revealCard 0.5s ease;
}

.mood-result-heading {
    color: #FF5555;
    font-size: 22px;
    font-weight: 900;
    letter-spacing: 2px;
    text-align: center;
    margin-bottom: 12px;
}

.mood-result-subtitle {
    color: #E5E5E5;
    text-align: center;
    margin-bottom: 22px;
}

.mood-game-card {
    background: rgba(255,255,255,0.035);
    border: 1px solid #603030;
    border-radius: 13px;
    padding: 18px;
    margin: 14px 0;
    transition: all 0.2s ease;
}

.mood-game-card:hover {
    background: rgba(180, 20, 20, 0.13);
    border-color: #FF5555;
    transform: translateY(-2px);
}

.mood-game-name {
    color: #FF6666;
    font-size: 21px;
    font-weight: 900;
    margin-bottom: 8px;
}

.mood-game-card p {
    color: #E5E5E5;
    line-height: 1.7;
    margin: 6px 0;
}

.mood-game-label {
    color: #FF9999;
    font-size: 11px;
    font-weight: 900;
    letter-spacing: 1.5px;
    margin-top: 10px;
}



/* ==========================================
   SPARKLING RED GALAXY BACKGROUND
========================================== */

html, body {
    min-height: 100%;
    background: #070207 !important;
    overflow-x: hidden !important;
}

/* Deep red animated atmosphere */
.gradio-container {
    background: transparent !important;
    position: relative !important;
    isolation: isolate;
}

/* Moving red aurora and glowing light clouds */
.gradio-container::before {
    content: "";
    position: fixed;
    inset: -25%;
    z-index: -2;
    pointer-events: none;
    background:
        radial-gradient(ellipse at 12% 22%, rgba(255, 0, 55, 0.34), transparent 27%),
        radial-gradient(ellipse at 82% 18%, rgba(190, 0, 45, 0.28), transparent 30%),
        radial-gradient(ellipse at 75% 82%, rgba(255, 25, 45, 0.24), transparent 29%),
        radial-gradient(ellipse at 18% 82%, rgba(120, 0, 35, 0.30), transparent 31%),
        linear-gradient(135deg, #050205 0%, #19030b 48%, #080207 100%);
    background-size: 160% 160%;
    animation: redGalaxyAurora 18s ease-in-out infinite alternate;
    will-change: background-position, transform;
}

/* Multiple tiny sparkling stars */
.gradio-container::after {
    content: "";
    position: fixed;
    inset: 0;
    z-index: -1;
    pointer-events: none;
    opacity: 0.78;
    background-image:
        radial-gradient(2px 2px at 7% 18%, rgba(255,255,255,.95) 45%, transparent 70%),
        radial-gradient(2px 2px at 18% 72%, rgba(255,90,120,.95) 45%, transparent 70%),
        radial-gradient(3px 3px at 31% 38%, rgba(255,220,225,.9) 40%, transparent 70%),
        radial-gradient(2px 2px at 43% 84%, rgba(255,35,75,.95) 45%, transparent 70%),
        radial-gradient(2px 2px at 56% 15%, rgba(255,255,255,.9) 45%, transparent 70%),
        radial-gradient(3px 3px at 68% 58%, rgba(255,75,105,.9) 40%, transparent 70%),
        radial-gradient(2px 2px at 79% 27%, rgba(255,225,230,.95) 45%, transparent 70%),
        radial-gradient(2px 2px at 91% 76%, rgba(255,35,70,.95) 45%, transparent 70%),
        radial-gradient(1px 1px at 14% 45%, rgba(255,255,255,.9) 45%, transparent 70%),
        radial-gradient(1px 1px at 37% 12%, rgba(255,100,130,.9) 45%, transparent 70%),
        radial-gradient(1px 1px at 62% 91%, rgba(255,255,255,.9) 45%, transparent 70%),
        radial-gradient(1px 1px at 88% 43%, rgba(255,100,130,.9) 45%, transparent 70%);
    background-size: 320px 320px;
    animation: redSparkleDrift 22s linear infinite, redSparkleTwinkle 3.5s ease-in-out infinite alternate;
}

/* Extra glowing light behind the heading */
.hero {
    position: relative;
    isolation: isolate;
}

.hero::before {
    content: "";
    position: absolute;
    z-index: -1;
    width: min(680px, 95%);
    height: 230px;
    left: 50%;
    top: 0;
    transform: translateX(-50%);
    background: radial-gradient(ellipse, rgba(255, 15, 65, 0.24), transparent 70%);
    filter: blur(25px);
    animation: redHeroGlow 4s ease-in-out infinite alternate;
    pointer-events: none;
}

/* Keep the cards readable while allowing the background to shine through */
.game-card {
    background: linear-gradient(135deg, rgba(30, 14, 20, 0.91), rgba(12, 8, 12, 0.94)) !important;
    border: 1px solid rgba(255, 75, 105, 0.38) !important;
    box-shadow:
        0 12px 38px rgba(0, 0, 0, 0.42),
        0 0 24px rgba(255, 15, 55, 0.09),
        inset 0 1px 0 rgba(255, 255, 255, 0.045) !important;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    transition: transform 0.3s ease, border-color 0.3s ease, box-shadow 0.3s ease;
}

.game-card:hover {
    transform: translateY(-3px);
    border-color: rgba(255, 90, 120, 0.7) !important;
    box-shadow:
        0 16px 42px rgba(0, 0, 0, 0.48),
        0 0 30px rgba(255, 20, 65, 0.16) !important;
}

@keyframes redGalaxyAurora {
    0% {
        background-position: 0% 20%;
        transform: scale(1) rotate(0deg);
    }
    50% {
        background-position: 65% 50%;
        transform: scale(1.06) rotate(1deg);
    }
    100% {
        background-position: 100% 85%;
        transform: scale(1.1) rotate(-1deg);
    }
}

@keyframes redSparkleDrift {
    from { background-position: 0 0; }
    to { background-position: 320px -320px; }
}

@keyframes redSparkleTwinkle {
    from { opacity: 0.38; }
    to { opacity: 0.95; }
}

@keyframes redHeroGlow {
    from { opacity: 0.55; transform: translateX(-50%) scale(0.92); }
    to { opacity: 1; transform: translateX(-50%) scale(1.08); }
}

@media (prefers-reduced-motion: reduce) {
    .gradio-container::before,
    .gradio-container::after,
    .hero::before {
        animation: none !important;
    }
    .game-card {
        transition: none !important;
    }
}


"""

# ==========================================
# 3. JAVASCRIPT - AUTOMATIC SCROLL
# ==========================================

scroll_to_result = """
() => {
    const result = document.getElementById("result-section");

    if (result) {
        result.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }

    return [];
}
"""


scroll_to_mood_result = """
() => {
    const result = document.getElementById("mood-section");
    if (result) {
        result.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }
    return [];
}
"""

# ==========================================
# 4. CREATE GRADIO APPLICATION
# ==========================================

with gr.Blocks(
    title="Find & Play | AI Game Finder",
    theme=gr.themes.Base(
        primary_hue="red",
        secondary_hue="rose",
        neutral_hue="slate"
    ),
    css=custom_css
) as demo:

    with gr.Column(elem_id="main-container"):

        # HEADER

        gr.HTML("""
        <div class="hero">

            <div class="logo">
                🎮 FIND <span>&</span> PLAY
            </div>

            <div class="tagline">
                YOUR GAME. YOUR MEMORIES. OUR AI.
            </div>

            <div class="hero-description">
                Forgotten the name of your favourite board game?
                <br>
                Describe what you remember.
                Let AI discover it for you!
            </div>

        </div>
        """)

        # GAME DESCRIPTION

        with gr.Column(elem_classes=["game-card"]):

            gr.HTML("""
                <div class="section-title">
                    🔴 ENTER YOUR GAME DESCRIPTION
                </div>

                <p class="section-description">
                    Tell us about the rules, players, cards,
                    pieces or gameplay. Even small clues can help!
                </p>
            """)

            description = gr.Textbox(
                label="Your memory",
                placeholder=(
                    "Example: Players roll dice, move their "
                    "colored tokens around a board and try "
                    "to reach home..."
                ),
                lines=4,
                max_lines=6,
                elem_id="game-input"
            )

            with gr.Row():

                find_button = gr.Button(
                    "🔍 FIND MY GAME",
                    variant="primary",
                    elem_id="find-button",
                    scale=3
                )

                clear_button = gr.Button(
                    "↻ CLEAR",
                    elem_id="clear-button",
                    scale=1
                )

        # EXAMPLES

        with gr.Column(
            elem_classes=["game-card"],
            elem_id="examples-area"
        ):

            gr.HTML("""
                <div class="section-title">
                    🎯 NEED SOME INSPIRATION?
                </div>

                <p class="section-description">
                    Select an example to try Find & Play.
                </p>
            """)

            gr.Examples(
                examples=[
                    ["Players match cards using colors and numbers."],
                    ["Players roll dice and move tokens around a board."],
                    ["Players use a striker to hit coins into corner pockets."],
                    ["Players remove wooden blocks without making a tower fall."],
                    ["Players arrange chess pieces to checkmate the opponent."],
                    ["Players mark numbers on tickets when numbers are announced."]
                ],
                inputs=description,
                label="Try these descriptions"
            )

        # GAME DISCOVERY

        with gr.Column(
            elem_classes=["game-card"],
            elem_id="result-section"
        ):

            gr.HTML("""
                <div class="section-title">
                    ✨ YOUR GAME DISCOVERY
                </div>

                <p class="section-description">
                    Your mystery game will appear here.
                    Get ready to find and play!
                </p>
            """)

            result = gr.HTML(
                value="""
                <div class="empty-result">
                    <div class="empty-icon">🎮</div>
                    <h2>Waiting for your game...</h2>
                    <p>
                        Enter a description above and press
                        FIND MY GAME.
                    </p>
                </div>
                """,
                elem_id="result-panel"
            )


        # ==========================================
        # PLAY BY MOOD
        # ==========================================

        with gr.Column(
            elem_classes=["game-card"],
            elem_id="mood-section"
        ):

            gr.HTML("""
                <div class="section-title">
                    🎭 PLAY BY MOOD
                </div>

                <p class="section-description">
                    Not sure what to play? Choose how you feel right now.
                    Find & Play will suggest games that match your vibe!
                </p>
            """)

            mood_choice = gr.Radio(
                choices=[
                    "😴 Relaxed",
                    "⚡ Energetic",
                    "🧠 Thoughtful",
                    "😂 Fun & Social",
                    "🏆 Competitive",
                    "👨‍👩‍👧‍👦 Family Time"
                ],
                value="🧠 Thoughtful",
                label="What's your mood today?",
                elem_id="mood-choice"
            )

            mood_button = gr.Button(
                "✨ FIND GAMES FOR MY MOOD",
                variant="primary",
                elem_id="mood-button"
            )

            mood_result = gr.HTML(
                value="""
                <div class="empty-result">
                    <div class="empty-icon">🎲</div>
                    <h2>Your mood. Your games.</h2>
                    <p>Choose a mood and discover what you can play!</p>
                </div>
                """,
                elem_id="mood-result"
            )

       

    # ==========================================
    # 5. BUTTON ACTIONS
    # ==========================================

    # FIND BUTTON

    click_event = find_button.click(
        fn=recommend_game,
        inputs=description,
        outputs=result,
        show_progress="minimal"
    )

    # Scroll after recommendation is generated

    click_event.then(
        fn=None,
        inputs=None,
        outputs=None,
        js=scroll_to_result
    )

    # ENTER KEY

    enter_event = description.submit(
        fn=recommend_game,
        inputs=description,
        outputs=result,
        show_progress="minimal"
    )

    enter_event.then(
        fn=None,
        inputs=None,
        outputs=None,
        js=scroll_to_result
    )


    # PLAY BY MOOD BUTTON

    mood_event = mood_button.click(
        fn=recommend_by_mood,
        inputs=mood_choice,
        outputs=mood_result,
        show_progress="minimal"
    )

    mood_event.then(
        fn=None,
        inputs=None,
        outputs=None,
        js=scroll_to_mood_result
    )

    # CLEAR BUTTON

    clear_button.click(
        fn=lambda: (
            "",
            """
            <div class="empty-result">
                <div class="empty-icon">🎮</div>
                <h2>Waiting for your game...</h2>
                <p>Describe another game and let us discover it!</p>
            </div>
            """
        ),
        inputs=None,
        outputs=[description, result]
    )

# ==========================================
# 6. LAUNCH APPLICATION
# ==========================================

# ==========================================
# 6. LAUNCH APPLICATION
# ==========================================

if __name__ == "__main__":

    os.environ["GRADIO_SERVER_NAME"] = "0.0.0.0"

    port = int(os.environ.get("PORT", 10000))

    print("APP: Reached launch section!", flush=True)
    print(f"APP: Using port {port}", flush=True)

    demo.launch(
        server_name="0.0.0.0",
        server_port=port,
        share=False
    )