import os
import json
from pathlib import Path
from functools import lru_cache

import numpy as np
import faiss
from dotenv import load_dotenv
from google import genai
from google.genai import types


# =========================================================
# 1. LOAD API KEY AND CREATE GEMINI CLIENT
# =========================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "Gemini API key not found. Add GEMINI_API_KEY to your .env file."
    )

client = genai.Client(api_key=api_key)


# =========================================================
# 2. FILE PATHS
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
VECTORSTORE_DIR = BASE_DIR / "vectorstore"

INDEX_PATH = VECTORSTORE_DIR / "games.index"
METADATA_PATH = VECTORSTORE_DIR / "metadata.json"

if not INDEX_PATH.exists():
    raise FileNotFoundError(
        f"FAISS index not found: {INDEX_PATH}\n"
        "Run create_embeddings.py first."
    )

if not METADATA_PATH.exists():
    raise FileNotFoundError(
        f"Metadata file not found: {METADATA_PATH}\n"
        "Run create_embeddings.py first."
    )


# =========================================================
# 3. LOAD FAISS AND GAME DOCUMENTS ONCE
#    Do not move these inside find_game().
# =========================================================

index = faiss.read_index(str(INDEX_PATH))

with open(METADATA_PATH, "r", encoding="utf-8") as file:
    documents = json.load(file)

# Limit retrieval to a small number of relevant documents.
TOP_K = 3

# Keep the same model names as your current working project.
EMBEDDING_MODEL = "gemini-embedding-001"
GENERATION_MODEL = "gemini-3.5-flash-lite"


# =========================================================
# 4. CACHE QUERY EMBEDDINGS
#    Repeated descriptions won't call the embedding API again.
# =========================================================

@lru_cache(maxsize=128)
def get_query_embedding(normalized_query):
    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=normalized_query,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY"
        )
    )

    vector = np.asarray(
        response.embeddings[0].values,
        dtype="float32"
    )

    return tuple(vector.tolist())


# =========================================================
# 5. CACHE COMPLETE ANSWERS
#    Repeating the same description can return immediately.
# =========================================================

@lru_cache(maxsize=64)
def find_game_cached(normalized_query):

    # Get embedding (cached when this query was searched before).
    query_vector = np.asarray(
        [get_query_embedding(normalized_query)],
        dtype="float32"
    )

    # Normalize before cosine-similarity search.
    faiss.normalize_L2(query_vector)

    # Retrieve only the top matching game documents.
    scores, indices = index.search(query_vector, TOP_K)

    retrieved_games = []

    for score, document_index in zip(scores[0], indices[0]):

        if document_index == -1:
            continue

        document = documents[document_index]

        retrieved_games.append(
            f"Game: {document['filename']}\n"
            f"Description:\n{document['content']}"
        )

    if not retrieved_games:
        return (
            "Likely Game: Not identified\n"
            "Explanation: No matching game information was found.\n"
            "Why it matches: The knowledge base did not return a result.\n"
            "Confidence: Low"
        )

    context = "\n\n".join(retrieved_games)

    # Shorter, focused prompt means less text for Gemini to process.
    prompt = f"""
Identify the board game the user describes.

Use ONLY the retrieved information. Do not invent facts.
If the evidence is weak, say you cannot confidently identify it.
Choose the best match and keep the answer concise.

RETRIEVED GAME INFORMATION:
{context}

USER DESCRIPTION:
{normalized_query}

Return exactly this format:
Likely Game: [game name]
Explanation: [one short sentence]
Why it matches: [one short sentence]
Confidence: [High, Medium, or Low]
"""

    result = client.models.generate_content(
        model=GENERATION_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.1,
            max_output_tokens=180
        )
    )

    if not result.text:
        return (
            "Likely Game: Not identified\n"
            "Explanation: Gemini returned an empty response.\n"
            "Why it matches: Please try describing the game differently.\n"
            "Confidence: Low"
        )

    return result.text.strip()


# =========================================================
# 6. MAIN FUNCTION USED BY app.py
# =========================================================

def find_game(user_query):

    if not user_query or not user_query.strip():
        return (
            "Likely Game: Not identified\n"
            "Explanation: Please enter a game description.\n"
            "Why it matches: No description was provided.\n"
            "Confidence: Low"
        )

    # Normalize whitespace and casing so equivalent repeated
    # descriptions can use the cache.
    normalized_query = " ".join(user_query.strip().split()).lower()

    try:
        return find_game_cached(normalized_query)

    except Exception as error:
        print(f"Game identification error: {error}")

        return (
            "Likely Game: Unable to identify\n"
            "Explanation: Something went wrong while searching for the game.\n"
            "Why it matches: Please check your internet connection and API setup.\n"
            "Confidence: Low"
        )


# =========================================================
# 7. OPTIONAL: CLEAR CACHE
#    Call this if you update your game documents and want
#    fresh results without restarting Python.
# =========================================================

def clear_search_cache():
    find_game_cached.cache_clear()
    get_query_embedding.cache_clear()


# =========================================================
# 8. TEST THE RAG PIPELINE
# =========================================================

if __name__ == "__main__":

    print("\n===== FIND & PLAY: GAME IDENTIFICATION =====")

    question = input("\nDescribe the board game you remember: ")

    answer = find_game(question)

    print("\n===== GAME RECOMMENDATION =====\n")
    print(answer)

    print("\nSearch complete.")
