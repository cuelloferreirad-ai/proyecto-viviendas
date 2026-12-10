from pathlib import Path
import pandas as pd

def extract(csv_path):
    path = Path(csv_path)
    if not path.exists(): raise FileNotFoundError(f"No existe el CSV: {path}")
    return pd.read_csv(path)
