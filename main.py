import argparse
from pathlib import Path

from core.model import SimpleModel
from core.logistic_model import LogisticModel
from pipeline.builder import ClinicalPipelineBuilder


def main():
    parser = argparse.ArgumentParser(
        description="VirusDiag : exercice pédagogique Builder et Strategy."
    )
    parser.add_argument(
        "--model", choices=["simple", "logistic"], default="simple"
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).resolve().parent / "data" / "patient_data.csv",
        help="Chemin du CSV d'entraînement (4 colonnes)."
    )
    args = parser.parse_args()

    strategies = {
        "simple": SimpleModel,
        "logistic": LogisticModel,
    }
    pipeline = (
        ClinicalPipelineBuilder()
        .with_dataset(args.data)
        .with_model(strategies[args.model]())
        .build()
    )
    print(f"Données chargées : {pipeline.train()} patients.")

    nouveau_patient = [[38.5, 90, 1]]
    diagnostic = pipeline.diagnosis(nouveau_patient)
    print("--- DIAGNOSTIC (SIMULATION) ---")
    print(f"Stratégie : {args.model}")
    print(f"Données patient : {nouveau_patient}")
    print(f"Résultat : {diagnostic}")


if __name__ == "__main__":
    main()
