def classify_theorem(statement: str) -> str:
    s = statement.lower()
    rules = {
        "Number theory": ["prime", "divisible", "integer", "even", "odd", "natural number"],
        "Algebra": ["equation", "polynomial", "factor", "group", "matrix"],
        "Geometry": ["triangle", "angle", "circle", "parallel", "perpendicular"],
        "Analysis": ["limit", "continuous", "derivative", "integral", "sequence"],
        "Combinatorics": ["subset", "permutation", "combination", "count", "sum of the first"],
    }
    for category, words in rules.items():
        if any(word in s for word in words):
            return category
    return "General mathematics"
