import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sqlalchemy.orm import Session

from app.models.case_base import CaseBase

def run_evaluation_pipeline(db: Session) -> list:
    """Mengambil data case base, melakukan split, dan menguji beberapa K"""
    
    cases = db.query(CaseBase).all()
    if not cases:
        raise ValueError("Case base masih kosong. Silakan upload dataset terlebih dahulu.")

    data = []
    for c in cases:
        data.append({
            'sex': c.sex, 'address': c.address, 'pstatus': c.pstatus,
            'romantic': c.romantic, 'famrel': c.famrel, 'studytime': c.studytime,
            'failures': c.failures, 'absences': c.absences, 'freetime': c.freetime,
            'goout': c.goout, 'label': c.label.value
        })
    df = pd.DataFrame(data)

    X = df.drop('label', axis=1)
    y = df['label']

    # Skenario pengujian sesuai konsep
    test_sizes = {"80:20": 0.2, "60:40": 0.4}
    k_values = [2, 3, 4, 5]
    
    results = []
    labels_order = ['Normal', 'Waspada', 'Bahaya']

    # 3. Looping skenario evaluasi
    for split_name, test_size in test_sizes.items():
        # Memisahkan data latih dan data uji
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )

        for k in k_values:
            # Setup KNN menggunakan Cosine Similarity
            knn = KNeighborsClassifier(n_neighbors=k, metric='cosine')
            knn.fit(X_train, y_train)
            
            # Prediksi data uji
            y_pred = knn.predict(X_test)

            # Perhitungan metrik evaluasi
            acc = accuracy_score(y_test, y_pred)
            prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
            rec = recall_score(y_test, y_pred, average='weighted', zero_division=0)
            f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
            
            # Confusion matrix
            cm = confusion_matrix(y_test, y_pred, labels=labels_order).tolist()

            results.append({
                "split_ratio": split_name,
                "k_value": k,
                "accuracy": round(acc * 100, 2),
                "precision": round(prec * 100, 2),
                "recall": round(rec * 100, 2),
                "f1_score": round(f1 * 100, 2),
                "confusion_matrix": cm
            })

    return results