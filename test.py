from utils.similarity import cosine_similarity

vector1 = [1, 2, 3]
vector2 = [2, 3, 4]

print(
    cosine_similarity(
        vector1,
        vector2
    )
)