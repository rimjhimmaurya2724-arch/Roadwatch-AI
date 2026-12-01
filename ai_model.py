
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline


# -----------------------------
# MODEL 1: CATEGORY PREDICTION
# -----------------------------

complaints = [
    "big pothole on road",
    "huge pothole near my house",
    "there are potholes on street",
    "road has many holes",
    "deep hole in road",
    "pothole causing traffic problems",

    "road is broken",
    "road surface is damaged",
    "cracked road surface",
    "road is badly damaged",
    "broken road needs repair",
    "damaged road condition",

    "street light is not working",
    "no light on road",
    "street lights are broken",
    "dark street at night",
    "road lights are not working",
    "street lamp is damaged",

    "garbage is lying on road",
    "waste is not collected",
    "trash everywhere",
    "garbage dumped on street",
    "dirty road with garbage",
    "waste collection problem",

    "water collected on road",
    "road is flooded",
    "drainage water overflowing",
    "waterlogging on street",
    "rainwater accumulated on road",
    "blocked drainage causing waterlogging"
]

categories = (
    ["Pothole"] * 6 +
    ["Road Damage"] * 6 +
    ["Street Light"] * 6 +
    ["Garbage"] * 6 +
    ["Waterlogging"] * 6
)

category_model = Pipeline([
    ("vectorizer", TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True
    )),
    ("classifier", MultinomialNB(alpha=0.1))
])

category_model.fit(complaints, categories)


def predict_category(description):
    return category_model.predict([description])[0]


# -----------------------------
# MODEL 2: PRIORITY PREDICTION
# -----------------------------

priority_complaints = [
    "small crack on road",
    "minor road damage",
    "small amount of garbage",
    "one street light not working",
    "minor water collection",

    "large pothole on busy road",
    "multiple potholes causing traffic",
    "road badly damaged",
    "drainage water overflowing",
    "garbage blocking the road",

    "deep pothole causing accidents",
    "major road collapse",
    "flooding blocking the entire road",
    "multiple street lights not working in a dangerous area",
    "severe waterlogging creating danger for commuters"
]

priorities = (
    ["Low"] * 5 +
    ["Medium"] * 5 +
    ["High"] * 5
)

priority_model = Pipeline([
    ("vectorizer", TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True
    )),
    ("classifier", MultinomialNB(alpha=0.1))
])

priority_model.fit(priority_complaints, priorities)


def predict_priority(description):
    return priority_model.predict([description])[0]
