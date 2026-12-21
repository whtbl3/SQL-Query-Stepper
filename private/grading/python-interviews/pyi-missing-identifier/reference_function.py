def missing_identifier(ids):
    missing = len(ids)
    for i, value in enumerate(ids):
        missing ^= i ^ value
    return missing
