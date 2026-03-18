import pandas as pd
import numpy as np
import pickle
import re

symptoms_df = pd.read_csv("data/disease_symptoms.csv")

precaution_df = pd.read_csv("data/symptom_precaution.csv")
drug_df = pd.read_csv("data/drug_database.csv")
interaction_df = pd.read_csv("data/drug_interactions.csv")
side_effect_df = pd.read_csv("data/drug_side_effects.csv")
treatment_df = pd.read_csv("data/disease_treatments.csv")
allergy_df = pd.read_csv("data/drug_allergy_classes_500.csv")


interaction_df['Drug 1'] = interaction_df['Drug 1'].str.lower().str.strip()
interaction_df['Drug 2'] = interaction_df['Drug 2'].str.lower().str.strip()
side_effect_df['Drug_Name'] = side_effect_df['Drug_Name'].str.lower().str.strip()
drug_df['Generic Name'] = drug_df['Generic Name'].str.lower().str.strip()
allergy_df['drug_name'] = allergy_df['drug_name'].str.lower().str.strip()
allergy_df['allergy_class'] = allergy_df['allergy_class'].str.lower().str.strip()

model = pickle.load(open("models/disease_model.pkl","rb"))
mlb = pickle.load(open("models/symptom_encoder.pkl","rb"))

def predict_disease(user_symptoms):

    input_vector = np.zeros(len(mlb.classes_))

    for symptom in user_symptoms:
        if symptom in mlb.classes_:
            idx = list(mlb.classes_).index(symptom)
            input_vector[idx] = 1

    probs = model.predict_proba([input_vector])[0]

    top3 = sorted(
        zip(model.classes_, probs),
        key=lambda x: x[1],
        reverse=True
    )[:3]

    best = top3[0][0]

    return best, top3
#checked
def get_precautions(disease):

    disease = disease.lower().strip()

    row = precaution_df[
        precaution_df.iloc[:,0].str.lower() == disease
    ]

    if row.empty:
        return []

    precautions = row.iloc[0,1:].dropna().tolist()

    return precautions

#checked
'''def check_allergy(meds, allergy):

    meds = [m.lower().strip() for m in meds]
    allergy = allergy.lower().strip()

    risky = side_effect_df[
        side_effect_df['Side_Effects'].str.contains(allergy, case=False, na=False)
    ]

    risky_drugs = risky['Drug_Name'].str.lower().str.strip().unique().tolist()

    return [m for m in meds if m in risky_drugs]'''

def check_allergy(meds, allergy):

    meds = [m.lower().strip() for m in meds]
    allergy = allergy.lower().strip()

    risky = allergy_df[
        (allergy_df["allergy_class"] == allergy) &
        (allergy_df["drug_name"].isin(meds))
    ]

    return risky["drug_name"].tolist()

#checked
def get_treatments(disease):

    disease = disease.lower()

    row = treatment_df[
        treatment_df.iloc[:,0].str.lower() == disease
    ]

    if row.empty:
        return []

    return row.iloc[0,1:].dropna().tolist()
def _norm(text):
    return re.sub(r"[^a-z0-9]+"," ", str(text).lower()).strip()

#checked modifed to match disease with first word in indications
def recommend_medicine(disease, available_meds):

    disease_norm = _norm(disease)
    tokens = [t for t in disease_norm.split() if len(t) > 2]
    #common alias help
    if disease_norm == "allergy":
        tokens += ["allergic", "rhinitis", "urticaria"]
    if disease_norm == "common cold":
        tokens += ["cold", "cough", "fever", "flu"]
    
    meds_norm = {_norm(m) for m in available_meds if _norm(m)}

    df = drug_df.copy()
    df["generic_norm"] = df["Generic Name"].fillna("").astype(str).map(_norm)
    df["ind_norm"] = df["Indications"].fillna("").map(_norm)

    possible = df[df["ind_norm"].apply(lambda s: any(t in s for t in tokens))]

    # exact + partial medicine name match
    rec = possible[
        possible["generic_norm"].isin(meds_norm) |
        possible["generic_norm"].apply(lambda g: any(g in m or m in g for m in meds_norm))
    ]

    return sorted(rec["generic_norm"].dropna().unique().tolist())

#checked
def check_interactions(meds):

    meds = [m.lower().strip() for m in meds]

    warnings = []

    for i in range(len(meds)):
        for j in range(i+1, len(meds)):

            drug1 = meds[i]
            drug2 = meds[j]

            interaction = interaction_df[
                ((interaction_df['Drug 1'] == drug1) & (interaction_df['Drug 2'] == drug2)) |
                ((interaction_df['Drug 1'] == drug2) & (interaction_df['Drug 2'] == drug1))
            ]

            if not interaction.empty:
                desc = interaction['Interaction Description'].values[0]
                warnings.append((drug1, drug2, desc))

    return warnings

#checked
def get_dosage(medicine):

    medicine = medicine.lower().strip()

    row = side_effect_df[
        side_effect_df['Drug_Name'].str.lower().str.contains(medicine, na=False)
    ]

    if row.empty:
        return "Dosage info not available"

    dosage = row['Dosage_mg'].mean()

    return f"Recommended dosage: {dosage} mg"

#redone 
def medical_assistant(symptoms, available_medicines, allergy=None):

    # 1️⃣ Predict disease
    disease, top3 = predict_disease(symptoms)

    # 2️⃣ Get precautions
    precautions = get_precautions(disease)

    # 3️⃣ Get treatments / remedies
    remedies = get_treatments(disease)

    # 4️⃣ Recommend medicines from user's available list
    # medicines = recommend_medicine(disease, available_medicines)
    medicines = []

    for d, _ in top3:
        meds = recommend_medicine(d, available_medicines)
        medicines.extend(meds)

    medicines = list(set(medicines))

    # 5️⃣ Check drug interactions
    interactions = check_interactions(medicines)

    # 6️⃣ Check allergies
    allergy_risk = []
    if allergy:
        allergy_risk = check_allergy(medicines, allergy)

    dosage_info = []
    for med in medicines:
        dosage_info.append({
            "medicine": med,
            "dosage": get_dosage(med)
        })

    return {
        "predicted_disease": disease,
        "possible_diseases": top3,
        "recommended_medicines": medicines,
        "dosage_information": dosage_info,
        "precautions": precautions,
        "home_remedies": remedies,
        "interaction_warnings": interactions,
        "allergy_warnings": allergy_risk
    }