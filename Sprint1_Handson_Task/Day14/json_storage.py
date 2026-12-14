
import json

filename = "trainees.json"

trainees = [
    {"name": "Giri", "score": 85},
    {"name": "Arun", "score": 90},
    {"name": "Priya", "score": 78}
]

# Store data in JSON file
with open(filename, "w") as file:
    json.dump(trainees, file, indent=4)

print("Trainee data saved successfully.")

# Read data from JSON file
with open(filename, "r") as file:
    loaded_data = json.load(file)

print("\nTrainee Details:")

for trainee in loaded_data:
    print("Name:", trainee["name"])
    print("Score:", trainee["score"])
