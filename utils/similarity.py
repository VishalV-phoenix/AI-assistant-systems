import math


def cosine_similarity(vector1, vector2):

    dot_product = 0

    for value1, value2 in zip(vector1, vector2):

        dot_product += value1 * value2

    magnitude1 = 0

    for value in vector1:

        magnitude1 += value * value

    magnitude1 = math.sqrt(magnitude1)

    magnitude2 = 0

    for value in vector2:

        magnitude2 += value * value

    magnitude2 = math.sqrt(magnitude2)

    if magnitude1 == 0 or magnitude2 == 0:

        return 0

    return dot_product / (magnitude1 * magnitude2)