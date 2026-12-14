"""The professor's rubric as data, not code: changing the rubric = editing this table, not the pipeline."""
RUBRIC = {
    "content": ["Answers the question", "Reason or evidence", "Applies a course idea", "Creative use, unprompted"],
    "organization": ["Main point", "Reason / evidence", "Example", "Conclusion"],
    "fluency": ["Flow and filler words", "Vocabulary range", "Grammar accuracy"],  # transcript-only items
}
ITEM_IDS = [f"{c}.{i}" for c, items in RUBRIC.items() for i in range(len(items))]
