


inventory = []


def add_item():
    item_id = input("Enter item ID: ")
    name = input("Enter item name: ")
    quantity = int(input("Enter quantity: "))
    price = float(input("Enter price: "))

    item = {
        "id": item_id,
        "name": name,
        "quantity": quantity,
        "price": price
    }

    inventory.append(item)
    print("Item added successfully!")


def search_item():
    item_id = input("Enter item ID to search: ")

    for item in inventory:
        if item["id"] == item_id:
            print("Item found:", item)
            return

    print("Item not found.")


def update_item():
    item_id = input("Enter item ID to update: ")

    for item in inventory:
        if item["id"] == item_id:
            item["quantity"] = int(input("Enter new quantity: "))
            item["price"] = float(input("Enter new price: "))
            print("Item updated successfully!")
            return

    print("Item not found.")


def delete_item():
    item_id = input("Enter item ID to delete: ")

    for item in inventory:
        if item["id"] == item_id:
            inventory.remove(item)
            print("Item deleted successfully!")
            return

    print("Item not found.")


def display_items():
    if not inventory:
        print("Inventory is empty.")
    else:
        for item in inventory:
            print(item)


while True:
    print("\n--- Inventory Manager ---")
    print("1. Add Item")
    print("2. Search Item")
    print("3. Update Item")
    print("4. Delete Item")
    print("5. Display Items")
    print("6. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        add_item()
    elif choice == "2":
        search_item()
    elif choice == "3":
        update_item()
    elif choice == "4":
        delete_item()
    elif choice == "5":
        display_items()
    elif choice == "6":
        print("Exiting Inventory Manager.")
        break
    else:
        print("Invalid choice. Try again.")
