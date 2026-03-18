import pandas as pd

data = pd.read_csv("data/treatments.csv")

def get_treatment(disease):
    row = data[data['Disease'] == disease]
    if not row.empty:
        return row.iloc[0]['Treatment']
    return "No treatment found"