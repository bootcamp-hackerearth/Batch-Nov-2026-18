
import requests


url = "https://jsonplaceholder.typicode.com/users"


try:
    response = requests.get(url, timeout=10)

    response.raise_for_status()

    users = response.json()

    print("User Details:")
    print("--------------------")

    for user in users:
        print("Name:", user["name"])
        print("Email:", user["email"])
        print("City:", user["address"]["city"])
        print()

except requests.exceptions.Timeout:
    print("Request timed out.")

except requests.exceptions.ConnectionError:
    print("Connection error. Check your internet.")

except requests.exceptions.HTTPError as error:
    print("HTTP error:", error)

except requests.exceptions.RequestException as error:
    print("Request failed:", error)
