from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from core.model_strategy import ModelStrategy


class LogisticModel(ModelStrategy):
    def __init__(self):
        self.model = make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=1000, random_state=42)
        )

    def fit(self, X, y):
        if set(y) != {0, 1}:
            raise ValueError("Le CSV doit contenir les classes 0 et 1.")
        self.model.fit(X, y)

    def predict(self, X):
        return self.model.predict_proba(X)[:, 1].tolist()
