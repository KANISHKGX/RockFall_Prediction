def categorize_risk(probability: float):

    if probability < 0.1:
        return "Low"
    elif probability < 0.4:
        return "Moderate"
    elif probability < 0.7:
        return "High"
    else:
        return "Critical"
