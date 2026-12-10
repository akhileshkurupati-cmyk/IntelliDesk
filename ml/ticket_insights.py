from collections import Counter
import re


STOP_WORDS = {
    "the", "is", "are", "was", "were", "a", "an", "and",
    "or", "but", "to", "of", "in", "on", "for", "with",
    "my", "our", "i", "we", "it", "this", "that", "have",
    "has", "had", "be", "been", "being", "am", "not",
    "me", "please", "when", "while", "whenever", "after",
    "before", "from", "at", "as", "by", "can", "cannot",
    "unable", "very", "keeps", "keep"
}


def analyze_tickets(tickets):

    if not tickets:
        return {
            "total_analyzed": 0,
            "common_problems": [],
            "recurring_incidents": [],
            "common_keywords": [],
            "category_insights": [],
            "recommendations": []
        }

    # 1. Find frequently reported problems
    problem_counts = Counter(
        ticket.title.strip().lower()
        for ticket in tickets
        if ticket.title
    )

    common_problems = [
        {
            "problem": problem.title(),
            "count": count
        }
        for problem, count in problem_counts.most_common(5)
    ]

    # 2. Identify recurring incidents
    recurring_incidents = [
        {
            "problem": problem.title(),
            "count": count
        }
        for problem, count in problem_counts.most_common()
        if count > 1
    ][:5]

    # 3. Extract common keywords
    all_words = []

    for ticket in tickets:

        text = f"{ticket.title} {ticket.description}".lower()

        words = re.findall(r"\b[a-z]{3,}\b", text)

        filtered_words = [
            word for word in words
            if word not in STOP_WORDS
        ]

        all_words.extend(filtered_words)

    keyword_counts = Counter(all_words)

    common_keywords = [
        {
            "keyword": word,
            "count": count
        }
        for word, count in keyword_counts.most_common(10)
    ]

    # 4. Analyse ticket categories
    category_counts = Counter(
        ticket.category for ticket in tickets
    )

    category_insights = [
        {
            "category": category,
            "count": count,
            "percentage": round(
                (count / len(tickets)) * 100, 2
            )
        }
        for category, count in category_counts.most_common()
    ]

    # 5. Generate support recommendations
    recommendations = []

    if category_counts:

        highest_category = category_counts.most_common(1)[0]

        recommendations.append(
            f"Focus more IT support resources on "
            f"{highest_category[0]}, which has "
            f"{highest_category[1]} reported tickets."
        )

    if recurring_incidents:

        problem = recurring_incidents[0]

        recommendations.append(
            f"Investigate the recurring issue "
            f"'{problem['problem']}', reported "
            f"{problem['count']} times."
        )

    if not recurring_incidents:
        recommendations.append(
            "No repeated ticket titles were identified."
        )

    return {
        "total_analyzed": len(tickets),
        "common_problems": common_problems,
        "recurring_incidents": recurring_incidents,
        "common_keywords": common_keywords,
        "category_insights": category_insights,
        "recommendations": recommendations
    }