# Clinical AI / VirusDiag - Prédiction d'infection

Exercice de **programmation orientée objet (POO)** appliquée à l'IA. Le projet
illustre la séparation des responsabilités, le polymorphisme et les Design
Patterns **Builder** et **Strategy**.

> Projet uniquement pédagogique : les résultats « Sain » et « Infecté » sont
> des étiquettes de simulation, pas un diagnostic médical validé.

## Architecture

```text
clinic_ai/
├── app/
│   └── clinical_predictor.py    # Conversion des probabilités en étiquettes
├── core/
│   ├── dataset.py               # Chargement du CSV
│   ├── model_strategy.py        # Strategy : contrat fit / predict
│   ├── model.py                 # SimpleModel : poids fixes
│   └── logistic_model.py         # LogisticModel : apprentissage supervisé
├── data/
│   └── patient_data.csv
├── pipeline/
│   ├── trainer.py               # Entraînement par délégation
│   ├── clinical_pipeline.py     # Produit du Builder
│   └── builder.py               # Construction du pipeline
├── tests/
│   └── test_patterns.py
├── main.py
└── requirements.txt
```

## Design Pattern Strategy

`ModelStrategy` est une classe abstraite qui impose deux méthodes :
`fit(X, y)` et `predict(X)`. La méthode `predict` renvoie une probabilité de
classe 1 par patient.

- `SimpleModel` : modèle de démonstration original, avec des poids fixes.
- `LogisticModel` : régression logistique scikit-learn avec standardisation
  des variables. Les deux classes 0 et 1 doivent être présentes dans le CSV.

`Trainer` et `ClinicalPredictor` utilisent le même contrat : leur code n'a pas
besoin de changer lorsque la stratégie change.

## Design Pattern Builder

`ClinicalPipelineBuilder` configure séparément le fichier CSV et la
stratégie de modèle. `build()` vérifie la configuration et assemble
`DatasetLoader` et `Trainer` dans un `ClinicalPipeline`. L'entraînement se
fait explicitement après la construction.

```python
from core.model import SimpleModel
from pipeline.builder import ClinicalPipelineBuilder

pipeline = (
    ClinicalPipelineBuilder()
    .with_dataset("data/patient_data.csv")
    .with_model(SimpleModel())
    .build()
)
pipeline.train()
print(pipeline.diagnosis([[38.5, 90, 1]]))
```

Pour entraîner des pipelines indépendants, utiliser un nouveau modèle et un
nouveau Builder pour chacun. Aucun Director n'est nécessaire pour ce montage
simple.

## Installation et exécution

Python 3.10 ou supérieur recommandé. Depuis la racine du dépôt :

```bash
python -m venv .venv
# Git Bash sous Windows :
source .venv/Scripts/activate
# Linux/macOS : source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py --model simple
python main.py --model logistic
```

L'option `--data chemin/vers/fichier.csv` permet de changer de CSV.
Le format attendu est : température, fréquence cardiaque, toux, infection
(0 ou 1). Le chemin par défaut référence le CSV du dépôt.

## Tests

```bash
python -m unittest discover -s tests -v
```

Les tests couvrent le contrat Strategy, la validation et la construction
différée du Builder, la prédiction avant entraînement, la régression du
comportement initial, les deux modèles, la gestion d'une classe manquante et
le chargement du CSV original. Il ne s'agit pas d'une validation clinique.
