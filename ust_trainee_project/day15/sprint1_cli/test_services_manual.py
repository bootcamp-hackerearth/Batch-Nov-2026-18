
from gradebook.services import fetch

print("Fetching trainee ID 1...")

result = fetch(1)

if result is not None:
    print("API request successful!")
    print("Name:", result.get("name"))
    print("Email:", result.get("email"))
    print("City:", result.get("address", {}).get("city"))
else:
    print("Could not fetch trainee information.")


print("\nTesting an invalid ID...")

invalid_result = fetch(9999)

print("Invalid ID result:", invalid_result)
