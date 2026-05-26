import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from imblearn.over_sampling import SMOTE

def calculate_ground_truth(df: pd.DataFrame) -> pd.DataFrame:
    """Menghitung Skor Akhir dan menentukan Label Klasifikasi"""

    df['ground_truth_score'] = (0.6 * df['Dalc']) + (0.4 * df['Walc'])

    # Label Klasifikasi Equal Interval
    conditions = [
        (df['ground_truth_score'] >= 1.00) & (df['ground_truth_score'] <= 2.33),
        (df['ground_truth_score'] > 2.33) & (df['ground_truth_score'] <= 3.67),
        (df['ground_truth_score'] > 3.67) & (df['ground_truth_score'] <= 5.00)
    ]
    choices = ['Normal', 'Waspada', 'Bahaya']
    df['label'] = np.select(conditions, choices, default='Normal')
    
    return df

def encode_categorical(df: pd.DataFrame) -> pd.DataFrame:
    """Mengubah nilai kategorikal menjadi 0 dan 1"""
    df['sex'] = df['sex'].map({'F': 0, 'M': 1})
    df['address'] = df['address'].map({'R': 0, 'U': 1})
    df['Pstatus'] = df['Pstatus'].map({'T': 0, 'A': 1})
    df['romantic'] = df['romantic'].map({'no': 0, 'yes': 1})
    
    return df

def normalize_numerical(df: pd.DataFrame) -> pd.DataFrame:
    """Normalisasi fitur numerik menggunakan Min-Max Scaler"""
    scaler = MinMaxScaler()
    num_cols = ['famrel', 'studytime', 'failures', 'absences', 'freetime', 'goout']
    df[num_cols] = scaler.fit_transform(df[num_cols])
    
    return df

def apply_smote(df: pd.DataFrame) -> pd.DataFrame:
    """Melakukan balancing data dan pembulatan kategorikal"""
    features = ['sex', 'address', 'Pstatus', 'famrel', 'studytime', 'failures', 'absences', 'freetime', 'goout', 'romantic']
    X = df[features]
    y = df['label']

    smote = SMOTE(random_state=42)
    X_resampled, y_resampled = smote.fit_resample(X, y)

    df_res = pd.DataFrame(X_resampled, columns=features)
    df_res['label'] = y_resampled

    # Pembulatan fitur kategorikal
    cat_cols = ['sex', 'address', 'Pstatus', 'romantic']
    df_res[cat_cols] = df_res[cat_cols].round().astype(int)

    df_res['original_dalc'] = df['Dalc']
    df_res['original_walc'] = df['Walc']
    df_res['ground_truth_score'] = df['ground_truth_score']
    
    df_res['is_synthetic'] = df_res.index >= len(df)

    return df_res

def process_full_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Fungsi utama (Orchestrator) yang memanggil seluruh pipeline"""
    df = calculate_ground_truth(df)
    df = encode_categorical(df)
    df = normalize_numerical(df)
    df_final = apply_smote(df)
    
    return df_final