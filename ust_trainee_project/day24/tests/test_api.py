
import requests

BASE_URL = "http://127.0.0.1:5000/api/v1/trainees"


# 1. CREATE TRAINEE
response = requests.post(
    BASE_URL,
    json={
        "name": "Anasudheen",
        "email": "anasudheen@example.com",
        "score": 85,
        "batch_id": 1
    }
)

print("\nCREATE TRAINEE")
print("Status:", response.status_code)
print("Response:", response.json())

trainee_id = response.json()["data"]["id"]


# 2. GET ALL TRAINEES
response = requests.get(BASE_URL)

print("\nGET ALL TRAINEES")
print("Status:", response.status_code)
print("Response:", response.json())


# 3. GET ONE TRAINEE
response = requests.get(f"{BASE_URL}/{trainee_id}")

print("\nGET ONE TRAINEE")
print("Status:", response.status_code)
print("Response:", response.json())


# 4. PUT - FULL REPLACEMENT
response = requests.put(
    f"{BASE_URL}/{trainee_id}",
    json={
        "name": "Anasudheen",
        "email": "anasudheen@example.com",
        "score": 90,
        "batch_id": 1
    }
)

print("\nPUT TRAINEE")
print("Status:", response.status_code)
print("Response:", response.json())


# 5. PATCH - PARTIAL UPDATE
response = requests.patch(
    f"{BASE_URL}/{trainee_id}",
    json={"score": 95}
)

print("\nPATCH TRAINEE")
print("Status:", response.status_code)
print("Response:", response.json())


# 6. FILTER PASSING TRAINEES
response = requests.get(
    BASE_URL,
    params={"status": "passing"}
)

print("\nPASSING TRAINEES")
print("Status:", response.status_code)
print("Response:", response.json())


# 7. PAGINATION
response = requests.get(
    BASE_URL,
    params={"page": 1, "per_page": 5}
)

print("\nPAGINATION")
print("Status:", response.status_code)
print("Response:", response.json())


# 8. GET TRAINEES BY BATCH
response = requests.get(f"{BASE_URL}/batches/1/trainees")

print("\nBATCH TRAINEES")
print("Status:", response.status_code)
print("Response:", response.json())


# 9. DELETE TRAINEE
response = requests.delete(f"{BASE_URL}/{trainee_id}")

print("\nDELETE TRAINEE")
print("Status:", response.status_code)
print("Response:", response.text)
