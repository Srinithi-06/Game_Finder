
import os
import json
from pathlib import Path

import numpy as np
import faiss
from dotenv import load_dotenv
from google import genai
from google.genai import types

# 1. Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

client = genai.Client(api_key=api_key)

# 2. Define folder locations
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data" / "games"
VECTORSTORE_DIR = BASE_DIR / "vectorstore"

VECTORSTORE_DIR.mkdir(exist_ok=True)

# 3. Read Markdown files
documents = []

for file_path in DATA_DIR.glob("*.md"):
    text = file_path.read_text(encoding="utf-8")

    documents.append({
        "filename": file_path.name,
        "content": text
    })

if not documents:
    raise ValueError("No Markdown files found inside data/games!")

print(f"Found {len(documents)} game documents.")

# 4. Convert documents into embeddings
embeddings = []

for document in documents:

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=document["content"],
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT"
        )
    )

    vector = response.embeddings[0].values

    embeddings.append(vector)

    print(f"Created embedding for {document['filename']}")

# 5. Convert embeddings into NumPy array
vectors = np.array(embeddings, dtype="float32")

# 6. Normalize vectors
faiss.normalize_L2(vectors)

# 7. Create FAISS index
dimension = vectors.shape[1]

index = faiss.IndexFlatIP(dimension)

index.add(vectors)

# 8. Save FAISS index
index_path = VECTORSTORE_DIR / "games.index"

faiss.write_index(index, str(index_path))

# 9. Save document information
metadata_path = VECTORSTORE_DIR / "metadata.json"

with open(metadata_path, "w", encoding="utf-8") as file:
    json.dump(documents, file, indent=4, ensure_ascii=False)

print("\nEmbeddings created successfully!")
print(f"Total documents: {len(documents)}")
print(f"Vector dimensions: {dimension}")
print(f"FAISS index saved at: {index_path}")
print(f"Metadata saved at: {metadata_path}")