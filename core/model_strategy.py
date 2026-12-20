from abc import ABC, abstractmethod


class ModelStrategy(ABC):
    """Contrat commun des stratégies de prédiction."""

    @abstractmethod
    def fit(self, X, y):
        """Entraîne ou initialise le modèle à partir de X et y."""

    @abstractmethod
    def predict(self, X):
        """Renvoie une liste de probabilités de classe 1, une par ligne."""
