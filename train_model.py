import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import pickle
from pathlib import Path

BASE = Path(__file__).parent
intents_csv = BASE/"intents.csv"
model_path = BASE/"model.pkl"

df = pd.read_csv(intents_csv)
X = df['text'].astype(str).str.lower().tolist()
y = df['intent'].tolist()

pipe = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1,2))), ("clf", LogisticRegression(max_iter=200))])
pipe.fit(X,y)

with open(model_path,"wb") as f:
    pickle.dump(pipe,f)

print("Training complete. Model saved to", model_path)
