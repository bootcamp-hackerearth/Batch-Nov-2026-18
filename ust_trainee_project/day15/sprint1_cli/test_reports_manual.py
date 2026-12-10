from gradebook.parsing import load_file
from gradebook.reports import list_records, summarise

records = load_file("trainees.txt")

print("ALL RECORDS (highest first):")

for record in list_records(records):
    print(record.name, record.score, record.grade)

print("\nPASSING RECORDS:")

for record in list_records(records, passing_only=True):
    print(record.name, record.score, record.grade)

print("\nGRADEBOOK SUMMARY:")

summary = summarise(records)

for key, value in summary.items():
    print(key, ":", value)

print("\nEMPTY RECORD TEST:")
print(summarise([]))