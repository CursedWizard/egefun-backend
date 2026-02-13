import random

def true_with_probability(probability: int):
    """
    Return True with probability specified in interval [0, 100]
    """
    assert probability >= 0 and probability <= 100
    if probability == 0:
        return False
    if probability == 100:
        return True

    return random.random() < (probability/100)
