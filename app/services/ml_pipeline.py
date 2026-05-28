import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import MinMaxScaler
from imblearn.over_sampling import SMOTE

def calculate_ground_truth(df: pd.DataFrame) -> pd.DataFrame:
    """Menghitung Skor Akhir dan menentukan Label Klasifikasi dengan Equal Interval"""

    df['ground_truth_score'] = (0.6 * df['Dalc']) + (0.4 * df['Walc'])

    # equal interval
    min_score = df['ground_truth_score'].min()
    max_score = df['ground_truth_score'].max()

    interval = (max_score - min_score) / 3

    batas1 = min_score + interval
    batas2 = min_score + (2 * interval)

    # Klasifikasi
    conditions = [
        (df['ground_truth_score'] >= min_score) & (df['ground_truth_score'] <= batas1),
        (df['ground_truth_score'] > batas1) & (df['ground_truth_score'] <= batas2),
        (df['ground_truth_score'] > batas2) & (df['ground_truth_score'] <= max_score)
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

def apply_smote_with_inverse(df: pd.DataFrame) -> pd.DataFrame:
    features = ['sex', 'address', 'Pstatus', 'famrel', 'studytime', 'failures', 'absences', 'freetime', 'goout', 'romantic']
    num_cols = ['famrel', 'studytime', 'failures', 'absences', 'freetime', 'goout']
    
    # 1. Normalisasi Sementara (Hanya untuk proses SMOTE)
    scaler = MinMaxScaler()
    df_normalized = df.copy()
    df_normalized[num_cols] = scaler.fit_transform(df[num_cols])

    X = df_normalized[features]
    y = df_normalized['label']

    # 2. Proses SMOTE
    knn_cosine = NearestNeighbors(n_neighbors=5, metric='cosine')
    smote = SMOTE(random_state=42, k_neighbors=knn_cosine)
    X_resampled, y_resampled = smote.fit_resample(X, y)

    # Data hasil balancing
    df_res = pd.DataFrame(X_resampled, columns=features)
    df_res['label'] = y_resampled

    # 3. Inverse Transform
    df_res[num_cols] = scaler.inverse_transform(df_res[num_cols])
    
    # pembulatan parameter numerik
    df_res[num_cols] = df_res[num_cols].round().astype(int)

    # 4. Pastikan data kategorikal tetap 0/1
    cat_cols = ['sex', 'address', 'Pstatus', 'romantic']
    df_res[cat_cols] = df_res[cat_cols].round().astype(int)

    # 5. Metadata Case Base
    original_length = len(df)
    df_res['original_dalc'] = None
    df_res['original_walc'] = None
    df_res['ground_truth_score'] = None

    df_res.loc[:original_length-1, 'original_dalc'] = df['Dalc'].values
    df_res.loc[:original_length-1, 'original_walc'] = df['Walc'].values
    df_res.loc[:original_length-1, 'ground_truth_score'] = df['ground_truth_score'].values

    df_res['is_synthetic'] = df_res.index >= original_length

    return df_res

def process_full_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = calculate_ground_truth(df)
    df = encode_categorical(df)
    
    df_final = apply_smote_with_inverse(df) 
    return df_final