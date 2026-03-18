import pandas as pd

data = pd.read_csv("data/precautions.csv")

def get_precautions(disease):
    row = data[data['Disease'] == disease]
    if not row.empty:
        return row.iloc[0,1:].dropna().tolist()
    return []