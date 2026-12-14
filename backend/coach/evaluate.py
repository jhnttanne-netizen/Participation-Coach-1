"""Lesson 25 + 26: how do we know the AI scorer is good? Compare it with the professor's own scores on turns it never saw.
Never tune the prompt on the same turns you report results on (overfitting, 'studying the answers')."""
from collections import Counter

def agreement(ai, prof):
    """ai, prof: lists of integer scores 1..4 for the same rubric items, same order."""
    n = len(ai); assert n == len(prof) and n > 0
    exact = sum(a == p for a, p in zip(ai, prof)) / n
    within1 = sum(abs(a - p) <= 1 for a, p in zip(ai, prof)) / n
    mae = sum(abs(a - p) for a, p in zip(ai, prof)) / n
    po = exact; ca, cp = Counter(ai), Counter(prof)
    pe = sum((ca[k] / n) * (cp[k] / n) for k in set(ca) | set(cp))
    kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0          # Cohen's kappa: agreement beyond chance
    return {"n": n, "exact": round(exact, 2), "within_1": round(within1, 2), "mae": round(mae, 2), "kappa": round(kappa, 2)}

def edit_rate(feedback_rows):
    """Share of drafts the professor had to change before approving: the product's real-world quality signal."""
    return round(sum(r["edited_by_professor"] for r in feedback_rows) / max(1, len(feedback_rows)), 2)

def by_group(rows):
    """rows: dicts with ai, prof, group (e.g. first_language). A model can look fine on average and still be unfair to one group (Lesson 25: biased data)."""
    groups = {}
    for r in rows: groups.setdefault(r["group"], {"ai": [], "prof": []})["ai"].append(r["ai"]); groups[r["group"]]["prof"].append(r["prof"])
    return {g: agreement(v["ai"], v["prof"]) for g, v in groups.items()}
