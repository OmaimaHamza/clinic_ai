import tempfile
import unittest
from pathlib import Path

from core.dataset import DatasetLoader
from core.logistic_model import LogisticModel
from core.model import SimpleModel
from core.model_strategy import ModelStrategy
from pipeline.builder import ClinicalPipelineBuilder
from pipeline.clinical_pipeline import ClinicalPipeline


class PatternsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "patients.csv"
        self.path.write_text(
            "temperature,pouls,toux,infection\n"
            "36,70,0,0\n37,75,0,0\n"
            "38.5,90,1,1\n39,100,1,1\n",
            encoding="utf-8"
        )

    def build(self, model, dataset=None):
        return (ClinicalPipelineBuilder()
                .with_dataset(dataset if dataset is not None else self.path)
                .with_model(model)
                .build())

    def test_strategy_contract(self):
        for model in (SimpleModel(), LogisticModel()):
            self.assertIsInstance(model, ModelStrategy)
        with self.assertRaises(TypeError):
            ModelStrategy()

    def test_missing_dataset(self):
        with self.assertRaises(ValueError):
            ClinicalPipelineBuilder().with_model(SimpleModel()).build()

    def test_missing_model(self):
        with self.assertRaises(ValueError):
            ClinicalPipelineBuilder().with_dataset(self.path).build()

    def test_invalid_model(self):
        with self.assertRaises(TypeError):
            ClinicalPipelineBuilder().with_model(object())

    def test_builder_does_not_load_data_or_train(self):
        missing = self.path.parent / "inexistant.csv"
        model = SimpleModel()
        pipeline = self.build(model, missing)
        self.assertIsInstance(pipeline, ClinicalPipeline)
        self.assertFalse(model.is_trained)
        self.assertIsNone(pipeline.predictor)
        with self.assertRaises(FileNotFoundError):
            pipeline.train()

    def test_before_training(self):
        with self.assertRaises(RuntimeError):
            self.build(SimpleModel()).diagnosis([[36, 70, 0]])

    def test_simple_behavior(self):
        pipeline = self.build(SimpleModel())
        self.assertEqual(pipeline.train(), 4)
        self.assertEqual(
            pipeline.diagnosis([[36, 70, 0], [38.5, 90, 1]]),
            ["Sain", "Infecté"]
        )

    def test_logistic_strategy(self):
        model = LogisticModel()
        pipeline = self.build(model)
        self.assertEqual(pipeline.train(), 4)
        patients = [[36, 70, 0], [38.5, 90, 1]]
        proba = model.predict(patients)
        self.assertEqual(len(proba), 2)
        self.assertTrue(all(0 <= value <= 1 for value in proba))
        self.assertEqual(pipeline.diagnosis(patients), ["Sain", "Infecté"])

    def test_logistic_rejects_single_class(self):
        model = LogisticModel()
        with self.assertRaises(ValueError):
            model.fit([[36, 70, 0], [37, 75, 0]], [0, 0])

    def test_failed_retraining_invalidates_predictor(self):
        pipeline = self.build(SimpleModel())
        pipeline.train()
        self.path.unlink()
        with self.assertRaises(FileNotFoundError):
            pipeline.train()
        with self.assertRaises(RuntimeError):
            pipeline.diagnosis([[36, 70, 0]])

    def test_repository_dataset(self):
        dataset = Path(__file__).resolve().parents[1] / "data" / "patient_data.csv"
        X, y = DatasetLoader(dataset).load_data()
        self.assertGreater(len(X), 0)
        for model in (SimpleModel(), LogisticModel()):
            with self.subTest(model=type(model).__name__):
                pipeline = self.build(model, dataset)
                self.assertEqual(pipeline.train(), len(X))
                self.assertIn(
                    pipeline.diagnosis([[38.5, 90, 1]]), ["Sain", "Infecté"]
                )


if __name__ == "__main__":
    unittest.main()
