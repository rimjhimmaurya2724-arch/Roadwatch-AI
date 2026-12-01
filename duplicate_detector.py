
import sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def check_duplicate(description, location, threshold=0.65):

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row

    existing_complaints = conn.execute("""
        SELECT id, title, description, location
        FROM complaints
    """).fetchall()

    conn.close()

    if not existing_complaints:
        return None

    # Compare complaints only from the same location
    matching_location = [
        complaint for complaint in existing_complaints
        if complaint["location"].strip().lower()
        == location.strip().lower()
    ]

    if not matching_location:
        return None

    descriptions = [
        complaint["description"]
        for complaint in matching_location
    ]

    descriptions.append(description)

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        stop_words="english"
    )

    try:
        vectors = vectorizer.fit_transform(descriptions)
    except ValueError:
        return None

    similarities = cosine_similarity(
        vectors[-1],
        vectors[:-1]
    )[0]

    best_index = similarities.argmax()
    best_score = similarities[best_index]

    if best_score >= threshold:

        return {
            "duplicate": True,
            "complaint_id": matching_location[best_index]["id"],
            "similarity": round(float(best_score) * 100, 2)
        }

    return None
