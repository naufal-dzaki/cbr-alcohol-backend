import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session
from collections import Counter

from app.models.case_base import CaseBase
from app.models.evaluation import Evaluation

# Batas absolut skala dataset untuk Min-Max Normalization
BOUNDARIES = {
    'famrel': (1.0, 5.0),
    'studytime': (1.0, 4.0),
    'failures': (0.0, 3.0),
    'absences': (0.0, 75.0),
    'freetime': (1.0, 5.0),
    'goout': (1.0, 5.0)
}

def normalize_value(val: float, feature: str) -> float:
    """Rumus Min-Max: x' = (x - min) / (max - min)"""
    min_val, max_val = BOUNDARIES[feature]
    val = max(min_val, min(max_val, val))
    return (val - min_val) / (max_val - min_val)

def encode_input(data: dict) -> dict:
    """Encoding data kategorikal ke 0/1"""
    return {
        'sex': 1 if data['sex'] == 'M' else 0,
        'address': 1 if data['address'] == 'U' else 0,
        'pstatus': 1 if data['pstatus'] == 'A' else 0,
        'romantic': 1 if data['romantic'] == 'yes' else 0,
    }

def run_cbr_diagnosis(db: Session, raw_input: dict) -> dict:
    # 1. Cek K Aktif
    active_eval = db.query(Evaluation).filter(Evaluation.is_active == True).first()
    k_value = active_eval.k_value if active_eval else 3 

    # 2. Ambil Case Base
    cases = db.query(CaseBase).all()
    if not cases:
        raise ValueError("Case Base kosong. Sistem tidak bisa melakukan diagnosis.")

    # 3. Encoding & Normalisasi Input Baru
    encoded = encode_input(raw_input)
    normalized_input = [
        encoded['sex'], encoded['address'], encoded['pstatus'], encoded['romantic'],
        normalize_value(raw_input['famrel'], 'famrel'),
        normalize_value(raw_input['studytime'], 'studytime'),
        normalize_value(raw_input['failures'], 'failures'),
        normalize_value(raw_input['absences'], 'absences'),
        normalize_value(raw_input['freetime'], 'freetime'),
        normalize_value(raw_input['goout'], 'goout')
    ]

    # 4. Bentuk Matriks Case Base
    case_ids = []
    case_matrix = []
    case_labels = []

    for c in cases:
        case_ids.append(c.id)
        case_labels.append(c.label.value)
        case_matrix.append([
            c.sex, c.address, c.pstatus, c.romantic,
            c.famrel, c.studytime, c.failures, c.absences, c.freetime, c.goout
        ])

    # 5. Hitung Cosine Similarity (RETRIEVE)
    input_array = np.array(normalized_input).reshape(1, -1)
    base_array = np.array(case_matrix)
    
    similarities = cosine_similarity(input_array, base_array)[0]

    # 6. Ambil Top-K Neighbors
    top_k_indices = similarities.argsort()[-k_value:][::-1]
    
    neighbors = []
    neighbor_labels = []
    max_sim = similarities[top_k_indices[0]]

    for rank, idx in enumerate(top_k_indices):
        neighbors.append({
            "case_base_id": case_ids[idx],
            "similarity": float(similarities[idx]),
            "label": case_labels[idx],
            "rank": rank + 1
        })
        neighbor_labels.append(case_labels[idx])

    # 7. KNN Voting (REUSE)
    predicted_label = Counter(neighbor_labels).most_common(1)[0][0]

    return {
        "k_used": k_value,
        "max_similarity": float(max_sim),
        "predicted_label": predicted_label,
        "neighbors": neighbors,
        "encoded_data": encoded
    }