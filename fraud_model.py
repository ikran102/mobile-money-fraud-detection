
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_auc_score
)


# MODEL CONFIGURATION

RANDOM_STATE = 42
DATASET_SIZE = 10000

FEATURES = [
    "amount",
    "transaction_frequency",
    "is_new_recipient"
]


# GENERATE SYNTHETIC MOBILE MONEY DATASET

def generate_dataset(size=DATASET_SIZE):

    rng = np.random.default_rng(RANDOM_STATE)

    amounts = np.clip(
        rng.lognormal(
            mean=8.5,
            sigma=1.5,
            size=size
        ),
        50,
        250000
    )

    frequencies = np.clip(
        rng.poisson(
            lam=3,
            size=size
        ) + 1,
        1,
        30
    )

    new_recipients = rng.choice(
        [0, 1],
        size=size,
        p=[0.70, 0.30]
    )

    # Simulated fraud risk relationships

    risk_score = (
        -5.0
        + 1.5 * np.log1p(amounts / 5000)
        + 0.35 * frequencies
        + 1.4 * new_recipients
        + 0.8 * (
            (amounts >= 30000)
            & (new_recipients == 1)
        )
    )

    # Convert risk scores into probabilities

    fraud_probability = (
        1 / (1 + np.exp(-risk_score))
    )

    # Generate fraud labels with randomness
    # to allow overlapping transaction behaviours

    fraud_labels = rng.binomial(
        1,
        fraud_probability
    )

    dataset = pd.DataFrame({

        "amount": np.round(amounts, 2),

        "transaction_frequency": frequencies,

        "is_new_recipient": new_recipients,

        "is_fraud": fraud_labels

    })

    return dataset


# PREPARE DATASET

df = generate_dataset()

X = df[FEATURES]

y = df["is_fraud"]


# SPLIT TRAINING AND TESTING DATA

X_train, X_test, y_train, y_test = train_test_split(

    X,

    y,

    test_size=0.20,

    random_state=RANDOM_STATE,

    stratify=y

)


# TRAIN RANDOM FOREST MODEL

model = RandomForestClassifier(

    n_estimators=150,

    max_depth=10,

    min_samples_leaf=15,

    random_state=RANDOM_STATE,

    n_jobs=-1

)

model.fit(X_train, y_train)


# EVALUATE MODEL PERFORMANCE

def evaluate_model():

    predictions = model.predict(X_test)

    probabilities = model.predict_proba(X_test)[:, 1]

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    )

    feature_importance = {

        feature: round(float(importance) * 100, 2)

        for feature, importance in zip(
            FEATURES,
            model.feature_importances_
        )

    }

    return {

        "model_name": "Random Forest Classifier",

        "dataset_type": "Synthetic mobile money transactions",

        "dataset_size": int(len(df)),

        "training_samples": int(len(X_train)),

        "testing_samples": int(len(X_test)),

        "normal_samples": int((y == 0).sum()),

        "fraud_samples": int((y == 1).sum()),

        "accuracy": round(
            accuracy_score(y_test, predictions) * 100,
            2
        ),

        "precision": round(
            precision_score(
                y_test,
                predictions,
                zero_division=0
            ) * 100,
            2
        ),

        "recall": round(
            recall_score(
                y_test,
                predictions,
                zero_division=0
            ) * 100,
            2
        ),

        "f1_score": round(
            f1_score(
                y_test,
                predictions,
                zero_division=0
            ) * 100,
            2
        ),

        "roc_auc": round(
            roc_auc_score(y_test, probabilities) * 100,
            2
        ),

        "confusion_matrix": matrix.tolist(),

        "true_negatives": int(matrix[0][0]),

        "false_positives": int(matrix[0][1]),

        "false_negatives": int(matrix[1][0]),

        "true_positives": int(matrix[1][1]),

        "feature_importance": feature_importance

    }


# STORE MODEL PERFORMANCE

MODEL_METRICS = evaluate_model()


def get_model_metrics():

    return MODEL_METRICS


# FRAUD DETECTION FUNCTION

def detect_fraud(
    amount,
    frequency,
    new_recipient
):

    transaction = pd.DataFrame([{

        "amount": float(amount),

        "transaction_frequency": int(frequency),

        "is_new_recipient": int(new_recipient)

    }], columns=FEATURES)


    # Predict fraud probability

    probability = float(
        model.predict_proba(transaction)[0][1]
    )


    # Classify transaction risk

    if probability >= 0.70:

        risk = "High Risk"

    elif probability >= 0.40:

        risk = "Suspicious"

    else:

        risk = "Normal"


    return {

        "fraud_probability": round(
            probability * 100,
            2
        ),

        "risk": risk

    }


# EXPORT SYNTHETIC DATASET

def export_dataset(
    filename="mobile_money_dataset.csv"
):

    df.to_csv(
        filename,
        index=False
    )

    return filename


# MODEL TESTING

if __name__ == "__main__":

    print("=" * 55)

    print("FRAUDGUARD MACHINE LEARNING ENGINE")

    print("=" * 55)

    print("\nModel Performance:\n")

    for key, value in MODEL_METRICS.items():

        print(f"{key}: {value}")


    print("\nTransaction Prediction Tests:\n")

    test_transactions = [

        (500, 1, 0),

        (15000, 5, 1),

        (90000, 10, 1)

    ]

    for amount, frequency, recipient in test_transactions:

        result = detect_fraud(
            amount,
            frequency,
            recipient
        )

        print(f"Amount: KSh {amount:,.2f}")

        print(f"Frequency: {frequency}")

        print(f"New recipient: {recipient}")

        print(f"Prediction: {result}")

        print("-" * 40)


    filename = export_dataset()

    print(f"\nDataset exported to: {filename}")

    print("\nMachine learning engine ready.")
