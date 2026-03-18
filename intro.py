import pandas as pd
import numpy as np
import pickle
drug_df = pd.read_csv("data/drug_database.csv")
print(drug_df['Generic Name'].head(20))