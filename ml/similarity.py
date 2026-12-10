from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def find_similar_tickets(new_title, new_description, historical_tickets, limit=3):

    if not new_description.strip() or not historical_tickets:
        return []

    # Combine historical ticket titles and descriptions
    historical_texts = [
        f"{ticket.title} {ticket.description}"
        for ticket in historical_tickets
    ]

    # Combine the new ticket title and description
    new_ticket_text = f"{new_title} {new_description}"

    all_texts = historical_texts + [new_ticket_text]

    # Convert text into TF-IDF vectors
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(all_texts)

    # Calculate cosine similarity
    similarity_scores = cosine_similarity(
        tfidf_matrix[-1],
        tfidf_matrix[:-1]
    )[0]

    # Rank tickets by similarity
    ranked_indices = similarity_scores.argsort()[::-1]

    similar_tickets = []

    for index in ranked_indices:

        score = similarity_scores[index]

        if score < 0.10:
            continue

        ticket = historical_tickets[index]

        similar_tickets.append({
            "id": ticket.id,
            "title": ticket.title,
            "description": ticket.description,
            "category": ticket.category,
            "priority": ticket.priority,
            "status": ticket.status,
            "similarity": round(float(score) * 100, 2)
        })

        if len(similar_tickets) == limit:
            break

    return similar_tickets