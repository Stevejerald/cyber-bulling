from flask import Flask, request, jsonify
from flask_cors import CORS
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression

app = Flask(__name__)
CORS(app)

# -------------------------
# Simple custom "lemmatizer" for demo
# -------------------------
lemmatizer_dict = {
    "running": "run",
    "runs": "run",
    "ran": "run",
    "played": "play",
    "playing": "play",
    "plays": "play",
    # Add more if needed
}

def lemmatize(word):
    return lemmatizer_dict.get(word, word)

def preprocess(text):
    # Simple tokenization: split by spaces
    tokens = text.lower().split()
    tokens = [lemmatize(t) for t in tokens]
    return " ".join(tokens)

# -------------------------
# Load bad words
# -------------------------
with open("badwords.txt", "r") as f:
    bad_words = [line.strip().lower() for line in f if line.strip()]

# Some example clean words
clean_words = ["hello", "hi", "how", "are", "you", "good", "morning", "night"]

# -------------------------
# Prepare training data
# -------------------------
X_train = bad_words + clean_words
y_train = [1]*len(bad_words) + [0]*len(clean_words)

X_train_processed = [preprocess(w) for w in X_train]

# Vectorize
vectorizer = CountVectorizer()
X_vec = vectorizer.fit_transform(X_train_processed)

# Train Logistic Regression
clf = LogisticRegression()
clf.fit(X_vec, y_train)

# -------------------------
# Flask Routes
# -------------------------
@app.route("/")
def index():
    return "Flask Word Blocker with Simple Model is running."

@app.route("/check_word", methods=["POST"])
def check_word():
    data = request.get_json()
    text = data.get("text", "")
    processed_text = preprocess(text)
    vec = vectorizer.transform([processed_text])
    pred = clf.predict(vec)[0]
    if pred == 1:
        # Find which bad word is in text
        for word in bad_words:
            if word in text.lower():
                return jsonify({"blocked": True, "word": word})
    return jsonify({"blocked": False})

@app.route("/add_word", methods=["POST"])
def add_word():
    data = request.get_json()
    word = data.get("word", "").strip().lower()
    if word and word not in bad_words:
        bad_words.append(word)
        with open("badwords.txt", "a") as f:
            f.write(f"{word}\n")
        # Retrain model
        X_train_new = bad_words + clean_words
        y_train_new = [1]*len(bad_words) + [0]*len(clean_words)
        X_train_proc_new = [preprocess(w) for w in X_train_new]
        X_vec_new = vectorizer.fit_transform(X_train_proc_new)
        clf.fit(X_vec_new, y_train_new)
        return jsonify({"success": True, "word": word})
    return jsonify({"success": False, "message": "Word exists or invalid."})

@app.route("/list_words", methods=["GET"])
def list_words():
    return jsonify({"bad_words": bad_words})

# -------------------------
if __name__ == "__main__":
    app.run(debug=True)
