from app.clinical_predictor import ClinicalPredictor


class ClinicalPipeline:
    """Produit du Builder : orchestre chargement, entraînement et prédiction."""

    def __init__(self, loader, trainer):
        self.loader = loader
        self.trainer = trainer
        self.predictor = None

    def train(self):
        # Invalider l'ancien prédicteur avant un nouvel entraînement.
        self.predictor = None
        X, y = self.loader.load_data()
        model = self.trainer.train(X, y)
        self.predictor = ClinicalPredictor(model)
        return len(X)

    def diagnosis(self, patient_data):
        if self.predictor is None:
            raise RuntimeError("Entraîner le pipeline d'abord.")
        return self.predictor.diagnosis(patient_data)
