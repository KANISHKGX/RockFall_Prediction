import numpy as np


def forecast_risk(fos_values):
    """
    Forecast risk based on FOS values.
    Risk increases as FOS decreases.
    Risk = max(0, (2.0 - FOS) / 2.0) to ensure risk is between 0 and 1
    """
    mean_fos = np.mean(fos_values)

    forecast = []

    for hour in range(1, 7):
        # FOS degrades slightly over time (gets worse)
        predicted_fos = mean_fos * (1 - 0.02 * hour)
        
        # Convert FOS to risk (inverse relationship)
        # When FOS = 2.0 or higher -> risk = 0
        # When FOS = 1.0 -> risk = 0.5
        # When FOS = 0 -> risk = 1.0
        if predicted_fos >= 2.0:
            predicted_risk = 0.0
        else:
            predicted_risk = max(0.0, min(1.0, (2.0 - predicted_fos) / 2.0))
        
        forecast.append({
            "hour_ahead": hour,
            "predicted_risk": round(float(predicted_risk), 3)
        })

    return forecast
