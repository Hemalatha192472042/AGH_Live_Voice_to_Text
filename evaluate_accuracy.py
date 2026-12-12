
import re

def normalize(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    return text.split()


def calculate_wer(reference, hypothesis):
    ref = normalize(reference)
    hyp = normalize(hypothesis)

    rows = len(ref) + 1
    cols = len(hyp) + 1

    dp = [[(0, 0, 0, 0) for _ in range(cols)] for _ in range(rows)]

    for i in range(1, rows):
        dp[i][0] = (i, 0, i, 0)

    for j in range(1, cols):
        dp[0][j] = (j, 0, 0, j)

    for i in range(1, rows):
        for j in range(1, cols):
            if ref[i - 1] == hyp[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                sub = dp[i - 1][j - 1]
                delete = dp[i - 1][j]
                insert = dp[i][j - 1]

                choices = [
                    (sub[0] + 1, sub[1] + 1, sub[2], sub[3]),
                    (delete[0] + 1, delete[1], delete[2] + 1, delete[3]),
                    (insert[0] + 1, insert[1], insert[2], insert[3] + 1)
                ]

                dp[i][j] = min(choices, key=lambda x: x[0])

    errors, substitutions, deletions, insertions = dp[-1][-1]

    wer = (errors / len(ref) * 100) if ref else 0
    accuracy = max(0, 100 - wer)

    return wer, accuracy, substitutions, deletions, insertions


print("\n===== AGH SPEECH RECOGNITION EVALUATION =====")

reference = input("\nEnter the sentence you actually spoke: ")
hypothesis = input("Enter the application's transcription: ")

wer, accuracy, sub, delete, insert = calculate_wer(
    reference, hypothesis
)

print("\n========== RESULTS ==========")
print(f"Word Error Rate (WER): {wer:.2f}%")
print(f"Word Accuracy: {accuracy:.2f}%")
print(f"Substitutions: {sub}")
print(f"Deletions: {delete}")
print(f"Insertions: {insert}")
print("=============================")
