
from gradebook.parsing import load_file
from gradebook.storage import save_records, load_records


# Load the original trainee records
records = load_file("trainees.txt")

# Save records into JSON
save_records(records, "gradebook.json")

print("Records saved successfully!")

# Load records back from JSON
restored_records = load_records("gradebook.json")

print("\nRestored records:")

for record in restored_records:
    print(record)

# Verify that the original and restored records match
print("\nOriginal and restored records match:",
      records == restored_records)
