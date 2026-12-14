trainees = [
    {"name": " priya ", "score": 88, "enrolled": True, "city": "Chennai"},
    {"name": "RAHUL", "score": 54, "enrolled": True, "city": "Bangalore"},
    {"name": " Sneha ", "score": 91, "enrolled": False, "city": "Chennai"},
    {"name": "arjun", "score": 73, "enrolled": True, "city": "Mumbai"},
    {"name": " MEERA ", "score": 47, "enrolled": True, "city": "Chennai"},
]

# 1. Cleaned names for ALL trainees.
# Loop version:
# cleaned_names = []
# for trainee in trainees:
#     cleaned_names.append(trainee["name"].strip().title())
cleaned_names = [trainee["name"].strip().title() for trainee in trainees]

# 2. Scores for enrolled trainees only.
# Loop version:
# enrolled_scores = []
# for trainee in trainees:
#     if trainee["enrolled"]:
#         enrolled_scores.append(trainee["score"])
enrolled_scores = [trainee["score"] for trainee in trainees if trainee["enrolled"]]

# 3. Cleaned name -> score for enrolled trainees who passed (score >= 60).
# Loop version:
# passed_scores = {}
# for trainee in trainees:
#     if trainee["enrolled"] and trainee["score"] >= 60:
#         passed_scores[trainee["name"].strip().title()] = trainee["score"]
passed_scores = {
    trainee["name"].strip().title(): trainee["score"]
    for trainee in trainees
    if trainee["enrolled"] and trainee["score"] >= 60
}

# 4. Unique cities from enrolled trainees only.
# Loop version:
# enrolled_cities = set()
# for trainee in trainees:
#     if trainee["enrolled"]:
#         enrolled_cities.add(trainee["city"])
enrolled_cities = {trainee["city"] for trainee in trainees if trainee["enrolled"]}

# 5. (cleaned_name, "PASS"/"FAIL") for enrolled trainees, via a ternary.
# Loop version:
# results = []
# for trainee in trainees:
#     if trainee["enrolled"]:
#         status = "PASS" if trainee["score"] >= 60 else "FAIL"
#         results.append((trainee["name"].strip().title(), status))
results = [
    (trainee["name"].strip().title(), "PASS" if trainee["score"] >= 60 else "FAIL")
    for trainee in trainees
    if trainee["enrolled"]
]

# Task 2: generator-expression aggregations, one expression each.

# 1. Total score of all enrolled trainees.
# Loop version:
# total_score = 0
# for trainee in trainees:
#     if trainee["enrolled"]:
#         total_score += trainee["score"]
total_score = sum(trainee["score"] for trainee in trainees if trainee["enrolled"])

# 2. Count of enrolled trainees who passed (score >= 60).
# Loop version:
# passed_count = 0
# for trainee in trainees:
#     if trainee["enrolled"] and trainee["score"] >= 60:
#         passed_count += 1
passed_count = sum(
    1 for trainee in trainees if trainee["enrolled"] and trainee["score"] >= 60
)

# 3. Average enrolled score, or 0.0 when nobody is enrolled.
# Loop version:
# total = count = 0
# for trainee in trainees:
#     if trainee["enrolled"]:
#         total += trainee["score"]
#         count += 1
# average_score = total / count if count else 0.0
average_score = (
    sum(trainee["score"] for trainee in trainees if trainee["enrolled"]) / count
    if (count := sum(1 for trainee in trainees if trainee["enrolled"]))
    else 0.0
)

# 4. True if ALL enrolled trainees have a cleaned name longer than 3 chars.
# Loop version:
# all_names_long = True
# for trainee in trainees:
#     if trainee["enrolled"] and len(trainee["name"].strip()) <= 3:
#         all_names_long = False
#         break
all_names_long = all(
    len(trainee["name"].strip()) > 3 for trainee in trainees if trainee["enrolled"]
)

# 5. True if ANY enrolled trainee scored 90 or above.
# Loop version:
# any_high = False
# for trainee in trainees:
#     if trainee["enrolled"] and trainee["score"] >= 90:
#         any_high = True
#         break
any_high = any(trainee["score"] >= 90 for trainee in trainees if trainee["enrolled"])

# Task 3: judgment calls — each is a comprehension for a direct one-pass build.

# 1. List comprehension: a direct filter-and-transform over the words.
sentence = "the quick brown fox jumps over the lazy dog"
long_words = [word.upper() for word in sentence.split() if len(word) > 4]

# 2. Dict comprehension: the name -> outcome mapping is the entire result.
certificate_status = {
    trainee["name"]
    .strip()
    .title(): ("certificate" if trainee["score"] >= 60 else "remediation")
    for trainee in trainees
    if trainee["enrolled"]
}

# 3. Nested comprehension: flatten every student's modules in one pass.
student_data = [
    {"name": "Alice", "modules": ["Git", "Python"]},
    {"name": "Bob", "modules": ["Git", "Agile"]},
]
trainee_modules = [
    (student["name"], module)
    for student in student_data
    for module in student["modules"]
]


def main() -> None:
    print(f"1. {cleaned_names}")
    print(f"2. {enrolled_scores}")
    print(f"3. {passed_scores}")
    # Sets are unordered, so the city names may print in any order.
    print(f"4. {enrolled_cities}")
    print(f"5. {results}")

    print()
    print("Generator Expression Aggregations")
    print(f"1. total_score:{total_score}")
    print(f"2. passed_count:{passed_count}")
    print(f"3. average_score:{average_score}")
    print(f"4. all_names_long:{all_names_long}")
    print(f"5. any_high:{any_high}")

    print()
    print("Task 3")
    print(f"1. long_words:{long_words}")
    print(f"2. certificate_status:{certificate_status}")
    print(f"3. trainee_modules:{trainee_modules}")


if __name__ == "__main__":
    main()
