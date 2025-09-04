from utils.intent_utils import load_model, predict_intent

model = load_model("models/model.pkl")
intent, confidence = predict_intent(model, "Show me hotels in Chennai")
print(intent, confidence)
