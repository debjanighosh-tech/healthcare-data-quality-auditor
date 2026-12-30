# Validation rules applied by the data quality audit pipeline.
VALIDATION_RULES = {
    "range": {
        "age": {"min": 0, "max": 120}
    },
    "allowed_values": {
        "gender": ["Male", "Female"]
    },
    "numeric_columns": ["age"]
}

# Matches bracketed age intervals such as "[0-10)", "[10-20)", "[80-90)"
AGE_INTERVAL_PATTERN = r"^\s*[\[\(]\s*(-?\d+(?:\.\d+)?)\s*-\s*(-?\d+(?:\.\d+)?)\s*[\]\)]\s*$"
