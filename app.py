import streamlit as st
import pickle
from utils.medical_engine import medical_assistant

# Load symptom encoder
mlb = pickle.load(open("models/symptom_encoder.pkl", "rb"))

st.set_page_config(page_title="AI Medical Assistant", layout="centered")

st.title("🩺 AI Medical Assistant")
st.write("Enter symptoms and medicines to get disease prediction and treatment advice.")

# ---------------------------
# Symptom Selection
# ---------------------------

symptoms = st.multiselect(
    "Select Symptoms",
    mlb.classes_
)

# ---------------------------
# Medicines user has
# ---------------------------

med_input = st.text_input(
    "Medicines you currently have (comma separated)",
    "paracetamol, clotrimazole"
)

available_medicines = [m.strip() for m in med_input.split(",") if m.strip()]

# ---------------------------
# Allergy input
# ---------------------------

allergy = st.text_input(
    "Allergy (optional)",
    ""
)

# ---------------------------
# Analyze button
# ---------------------------

if st.button("Analyze"):

    if len(symptoms) == 0:
        st.warning("Please select at least one symptom.")
    else:

        result = medical_assistant(
            symptoms=symptoms,
            available_medicines=available_medicines,
            allergy=allergy
        )

        st.divider()

        # ---------------------------
        # Disease Prediction
        # ---------------------------

        # st.subheader("Predicted Disease")
        # st.success(result["predicted_disease"])
        st.subheader("Possible Diseases")
        for disease, prob in result["possible_diseases"]:
             st.write(f"{disease} — {round(prob*100,2)}%")
        # ---------------------------
        # Precautions
        # ---------------------------

        st.subheader("Precautions")

        if result["precautions"]:
            for p in result["precautions"]:
                st.write("•", p)
        else:
            st.write("No precaution data available")

        # ---------------------------
        # Treatments
        # ---------------------------

        st.subheader("Treatments / Remedies")

        if result["home_remedies"]:
            for t in result["home_remedies"]:
                st.write("•", t)
        else:
            st.write("No treatment data available")

        # ---------------------------
        # Medicine Recommendation
        # ---------------------------

        st.subheader("Recommended Medicines From Your List")

        if result["recommended_medicines"]:
            for med in result["recommended_medicines"]:
                st.write("•", med)
        else:
            st.write("None of your medicines match the treatment")

        # ---------------------------
        # Dosage
        # ---------------------------

        st.subheader("Dosage Information")

        if result["dosage_information"]:
            for d in result["dosage_information"]:
                st.write(f"{d['medicine']} → {d['dosage']}")
        else:
            st.write("No dosage data available")

        # ---------------------------
        # Drug Interaction
        # ---------------------------

        st.subheader("Drug Interaction Warnings")

        if result["interaction_warnings"]:
            for w in result["interaction_warnings"]:
                st.warning(f"{w[0]} + {w[1]} → {w[2]}")
        else:
            st.success("No dangerous drug interactions detected")

        # ---------------------------
        # Allergy Check
        # ---------------------------

        st.subheader("Allergy Warnings")

        if result["allergy_warnings"]:
            for a in result["allergy_warnings"]:
                st.warning(f"{a} may trigger your allergy")
        else:
            st.success("No allergy risks detected")