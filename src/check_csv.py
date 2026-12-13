from .config import DATA_CSV
import pandas as pd

print("Arquivo CSV:", DATA_CSV)

df = pd.read_csv(DATA_CSV)
print("Shape:", df.shape)
print(df.head())
