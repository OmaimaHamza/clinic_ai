from core.dataset import DatasetLoader
from core.model_strategy import ModelStrategy
from pipeline.clinical_pipeline import ClinicalPipeline
from pipeline.trainer import Trainer


class ClinicalPipelineBuilder:
    """Construit un pipeline, sans charger le CSV ni entraîner le modèle."""

    def __init__(self):
        self._path = None
        self._model = None

    def with_dataset(self, path):
        self._path = path
        return self

    def with_model(self, model: ModelStrategy):
        if not isinstance(model, ModelStrategy):
            raise TypeError("Stratégie de modèle invalide.")
        self._model = model
        return self

    def build(self):
        if not self._path or self._model is None:
            raise ValueError("Dataset et modèle sont obligatoires.")
        loader = DatasetLoader(self._path)
        trainer = Trainer(self._model)
        return ClinicalPipeline(loader, trainer)
