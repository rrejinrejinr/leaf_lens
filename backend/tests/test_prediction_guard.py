from app.services.prediction_guard import evaluate_confidence, is_healthy_label


def make_preds(*confidences):
    return [
        {"label": f"Crop___Disease{i}", "crop": "Crop", "disease": f"Disease{i}", "confidence": c}
        for i, c in enumerate(confidences)
    ]


def test_high_confidence_with_clear_gap_is_confident():
    result = evaluate_confidence(make_preds(0.95, 0.03, 0.02))
    assert result.status == "confident"
    assert result.reason is None


def test_low_top_confidence_is_uncertain():
    result = evaluate_confidence(make_preds(0.45, 0.30, 0.25))
    assert result.status == "uncertain"
    assert "threshold" in result.reason


def test_close_top_two_is_uncertain_even_if_top_is_high():
    result = evaluate_confidence(make_preds(0.65, 0.60, 0.10))
    assert result.status == "uncertain"
    assert "ambiguous" in result.reason


def test_empty_predictions_is_uncertain():
    result = evaluate_confidence([])
    assert result.status == "uncertain"


def test_is_healthy_label_matches_healthy_case_insensitive():
    assert is_healthy_label("Tomato", "healthy") is True
    assert is_healthy_label("Tomato", "Healthy") is True
    assert is_healthy_label("Tomato", "Late blight") is False