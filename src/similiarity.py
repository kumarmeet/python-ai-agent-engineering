import numpy as np


def cosine_similarity(vec_1, vec_2):
    v1 = np.array(vec_1)
    v2 = np.array(vec_2)

    if v1.shape != v2.shape:
        raise ValueError("Vectors must have the same dimensions")

    denominator = np.linalg.norm(v1) * np.linalg.norm(v2)

    if denominator == 0:
        raise ValueError("Zero vectors are not valid")

    return np.clip(np.dot(v1, v2) / denominator, -1.0, 1.0)
