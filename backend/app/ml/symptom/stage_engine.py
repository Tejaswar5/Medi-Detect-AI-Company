def calculate_stage(confidence: float):
    """
    Prototype screening/severity assessment.

    This is NOT a medically validated disease stage.
    """

    if confidence >= 0.80:
        return "High Risk"

    elif confidence >= 0.50:
        return "Moderate"

    elif confidence >= 0.25:
        return "Low Risk"

    else:
        return "Needs Further Evaluation"