import pandas as pd
from typing import Tuple


def build_features(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
    # Expect a column 'readmitted_30d' as label if present
    label = None
    if 'readmitted_30d' in df.columns:
        label = df['readmitted_30d']
        df = df.drop(columns=['readmitted_30d'])

    # Simple numeric encoding for demo purposes
    df = df.copy()
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].astype('category').cat.codes
    df = df.fillna(0)

    return df, label