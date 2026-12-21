"""Which chunk to re-record next, within the budget (pure, so it can be tested without the model)."""
MAX_ROUNDS = 2


def next_action(flagged, rounds, gens_used, gens_first_pass, cands):
    """Earliest flagged chunk with rounds left whose re-take (cands takes) fits the budget of 2x the first
    pass (extra takes <= one first pass). None = stop."""
    left = 2 * gens_first_pass - gens_used
    for k in range(len(flagged)):
        if flagged[k] and rounds[k] < MAX_ROUNDS and cands <= left:
            return k
    return None
