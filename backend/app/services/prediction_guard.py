"""Decide whether a prediction is confident enough to show as a disease name,
or should be shown as "uncertain" instead.

Two thresholds, both adjustable:
- CONFIDENT_THRESHOLD: top prediction must be at least this sure.
- AMBIGUOUS_GAP: if the top-2 predictions are this close, it is too close to call.
"""
from dataclasses import dataclass

CONFIDENT_THRESHOLD = 0.60
AMBIGUOUS_GAP = 0.15


@dataclass
class GuardResult:
    status: str          # "confident" or "uncertain"
    reason: str | None    # why it is uncertain, or None if confident


def evaluate_confidence(top_predictions: list[dict]) -> GuardResult:
    """top_predictions is the list returned by classifier.predict(), sorted
    from most to least likely, each with a "confidence" key.
    """
    if not top_predictions:
        return GuardResult(status="uncertain", reason="No predictions were returned.")

    top = top_predictions[0]["confidence"]

    if top < CONFIDENT_THRESHOLD:
        return GuardResult(
            status="uncertain",
            reason=(
                f"The model's top confidence ({top:.0%}) is below the "
                f"{CONFIDENT_THRESHOLD:.0%} threshold used to call a result confident."
            ),
        )

    if len(top_predictions) > 1:
        second = top_predictions[1]["confidence"]
        if (top - second) < AMBIGUOUS_GAP:
            return GuardResult(
                status="uncertain",
                reason=(
                    f"The top two predictions are close ({top:.0%} vs {second:.0%}), "
                    "so the result is too ambiguous to call confidently."
                ),
            )

    return GuardResult(status="confident", reason=None)


def is_healthy_label(crop: str, disease: str) -> bool:
    """The dataset marks healthy leaves with the word 'healthy' in the label."""
    return disease.strip().lower() == "healthy"