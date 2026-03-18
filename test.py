from utils.medical_engine import medical_assistant

result = medical_assistant(
    symptoms=["itching","skin_rash"],
    available_medicines=["clotrimazole","paracetamol"],
    allergy="rash"
)

print(result)