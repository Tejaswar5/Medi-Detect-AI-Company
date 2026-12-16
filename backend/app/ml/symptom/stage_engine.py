def calculate_stage(confidence: float):
    """Return a non-clinical screening label; never infer medical severity."""
    if not 0.0 <= confidence <= 1.0:
        return "Screening result requires validation"
    return "AI screening result"