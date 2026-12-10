import logging

from gradebook.parsing import parse_line, load_file
from gradebook.errors import RecordFormatError

logging.basicConfig(level=logging.WARNING)

# Test 1: Parse a valid line
alice = parse_line("Alice:92")
print("Single record:", alice)

# Test 2: Parse an invalid line
try:
    parse_line("David:abc")
except RecordFormatError as error:
    print("Parsing error:", error)
    print("Original cause:", type(error.__cause__).__name__)

# Test 3: Load a file containing valid and invalid records
records = load_file("trainees_messy.txt")

print("\nSuccessfully loaded records:")

for record in records:
    print(record)

print("\nTotal valid records:", len(records))