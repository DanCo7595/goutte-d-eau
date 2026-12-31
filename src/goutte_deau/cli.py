"""Points d'entrée CLI : collecte, entraînement, évaluation."""

from __future__ import annotations

import json
import logging
import sys


def _configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def collect_cmd() -> None:
    """Collecte + nettoyage + stockage SQLite."""
    _configure_logging()
    from goutte_deau.collect.collector import collect_and_store

    summary = collect_and_store()
    print(json.dumps(summary, indent=2, ensure_ascii=False))


def train_cmd() -> None:
    """Entraîne le modèle et écrit les métriques."""
    _configure_logging()
    from goutte_deau.model.train import train_model

    metrics = train_model()
    print(json.dumps(metrics, indent=2, ensure_ascii=False))


def evaluate_cmd() -> None:
    """Ré-évalue à partir du modèle sauvegardé / métriques déjà calculées."""
    _configure_logging()
    from pathlib import Path

    from goutte_deau.config import get_settings
    from goutte_deau.model.train import train_model

    settings = get_settings()
    # Ré-entraîner garantit des métriques fraîches cohérentes avec la base
    metrics = train_model(settings)
    path = Path(settings.metrics_path)
    print(f"Métriques écrites dans {path}")
    print(json.dumps(metrics["test"], indent=2, ensure_ascii=False))


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    if not argv:
        print("Usage: python -m goutte_deau.cli [collect|train|evaluate]")
        return 1
    cmd = argv[0]
    if cmd == "collect":
        collect_cmd()
    elif cmd == "train":
        train_cmd()
    elif cmd == "evaluate":
        evaluate_cmd()
    else:
        print(f"Commande inconnue : {cmd}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
