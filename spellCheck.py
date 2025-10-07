def build_vocabulary():
    vocabulary = set()
    for keywords in keyword_repository["actions"].values():
        vocabulary.update(keywords)
    for keywords in keyword_repository["subjects"].values():
        vocabulary.update(keywords)
    return vocabulary

vocabulary = build_vocabulary()
def levenshtein_distance(word1, word2):
    dp = [[0 for _ in range(len(word2)+1)] for _ in range(len(word1)+1)]
    for i in range(len(word1)+1):
        for j in range(len(word2)+1):
            if i == 0:
                dp[i][j] = j
            elif j == 0:
                dp[i][j] = i
            elif word1[i-1] == word2[j-1]:
                dp[i][j] = dp[i-1][j-1]
            else:
                dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
    return dp[-1][-1]

def spellcheck_query(query, vocabulary):
    tokens = tokenize_query(query)
    corrected_tokens = []
    for token in tokens:
        if token not in vocabulary:
            corrected_token = correct_spelling(token, vocabulary)
            corrected_tokens.append(corrected_token if corrected_token else token)
        else:
            corrected_tokens.append(token)
    return " ".join(corrected_tokens)
