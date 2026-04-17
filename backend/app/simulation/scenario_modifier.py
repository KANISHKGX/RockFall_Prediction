def modify_scenario(data):

    rainfall = data.current_rainfall * (1 + data.rainfall_increase_percent / 100)
    displacement = data.current_displacement * (1 + data.blast_intensity_change / 100)

    return {
        "rainfall": rainfall,
        "displacement": displacement,
        "pore_pressure": data.pore_pressure
    }
