import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session
from collections import Counter

from app.models.case_base import CaseBase
from app.models.evaluation import Evaluation


def calculate_boundaries(cases):
    boundaries = {}

    features = [
        'famrel', 'studytime', 'failures',
        'absences', 'freetime', 'goout'
    ]

    for feature in features:
        values = [getattr(c, feature) for c in cases]

        boundaries[feature] = (
            min(values),
            max(values)
        )

    return boundaries


def normalize_value(val: float, feature: str, boundaries: dict) -> float:
    min_val, max_val = boundaries[feature]

    if max_val == min_val:
        return 0.0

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
    active_eval = db.query(Evaluation).filter(
        Evaluation.is_active == True
    ).first()

    k_value = active_eval.k_value if active_eval else 3

    # 2. Ambil Case Base
    cases = db.query(CaseBase).all()

    if not cases:
        raise ValueError("Case Base kosong.")

    # 3. Hitung Dynamic Boundaries
    dynamic_boundaries = calculate_boundaries(cases)

    # 4. Encoding & Normalisasi Input
    encoded = encode_input(raw_input)

    normalized_input = [
        encoded['sex'],
        encoded['address'],
        encoded['pstatus'],
        encoded['romantic'],

        normalize_value(
            raw_input['famrel'],
            'famrel',
            dynamic_boundaries
        ),

        normalize_value(
            raw_input['studytime'],
            'studytime',
            dynamic_boundaries
        ),

        normalize_value(
            raw_input['failures'],
            'failures',
            dynamic_boundaries
        ),

        normalize_value(
            raw_input['absences'],
            'absences',
            dynamic_boundaries
        ),

        normalize_value(
            raw_input['freetime'],
            'freetime',
            dynamic_boundaries
        ),

        normalize_value(
            raw_input['goout'],
            'goout',
            dynamic_boundaries
        )
    ]

    # 5. Bentuk Matriks Case Base
    case_ids = []
    case_matrix = []
    case_labels = []

    for c in cases:
        case_ids.append(c.id)
        case_labels.append(c.label.value)

        case_matrix.append([
            c.sex,          
            c.address,      
            c.pstatus,      
            c.romantic,     
            
            # Parameter numerik dinormalisasi saat itu juga menggunakan dynamic_boundaries
            normalize_value(c.famrel, 'famrel', dynamic_boundaries),
            normalize_value(c.studytime, 'studytime', dynamic_boundaries),
            normalize_value(c.failures, 'failures', dynamic_boundaries),
            normalize_value(c.absences, 'absences', dynamic_boundaries),
            normalize_value(c.freetime, 'freetime', dynamic_boundaries),
            normalize_value(c.goout, 'goout', dynamic_boundaries)
        ])

    # 6. Cosine Similarity
    input_array = np.array(normalized_input).reshape(1, -1)
    base_array = np.array(case_matrix)

    similarities = cosine_similarity(
        input_array,
        base_array
    )[0]

    # 7. Top-K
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
    
    # Hitung jumlah kemunculan tiap label di Top-K
    label_counts = Counter(neighbor_labels)
    
    # Cari jumlah voting terbanyak (suara mayoritas)
    max_votes = max(label_counts.values())
    
    # Kumpulkan label apa saja yang mendapat voting terbanyak (bisa 1 atau lebih)
    tied_labels = [label for label, count in label_counts.items() if count == max_votes]
    
    # Cek apakah terjadi TIE
    if len(tied_labels) == 1:
        # Jika HANYA ADA 1 pemenang (TIDAK TIE), langsung tetapkan sebagai hasil
        predicted_label = tied_labels[0]
    else:
        # JIKA TERJADI TIE, hitung rata-rata similarity dari masing-masing label yang seri
        best_label = None
        best_avg_sim = -1.0
        
        for label in tied_labels:
            # Ambil semua nilai similarity khusus untuk label ini yang masuk di Top-K
            sims = [n["similarity"] for n in neighbors if n["label"] == label]
            
            # Hitung rata-rata similarity
            avg_sim = sum(sims) / len(sims)
            
            # Bandingkan dan cari label dengan rata-rata similarity terbesar
            if avg_sim > best_avg_sim:
                best_avg_sim = avg_sim
                best_label = label
                
        predicted_label = best_label

    full_processed_data = {
        'sex': encoded['sex'],
        'address': encoded['address'],
        'pstatus': encoded['pstatus'],
        'romantic': encoded['romantic'],
        'famrel': normalized_input[4],
        'studytime': normalized_input[5],
        'failures': normalized_input[6],
        'absences': normalized_input[7],
        'freetime': normalized_input[8],
        'goout': normalized_input[9]
    }

    return {
        "k_used": k_value,
        "max_similarity": float(max_sim),
        "predicted_label": predicted_label,
        "neighbors": neighbors,
        "encoded_data": full_processed_data 
    }