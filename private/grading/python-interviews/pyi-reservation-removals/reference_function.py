def min_removals(reservations):
    kept, last_end = 0, None
    for start, end in sorted(reservations, key=lambda r: r[1]):
        if last_end is None or start >= last_end:
            kept += 1
            last_end = end
    return len(reservations) - kept
