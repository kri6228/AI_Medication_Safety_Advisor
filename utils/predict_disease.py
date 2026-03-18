import joblib
import pandas as pd

model = joblib.load("models/disease_model.pkl")

def predict_disease(symptom_vector):
    prediction = model.predict([symptom_vector])
    return prediction[0]