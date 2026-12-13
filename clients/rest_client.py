import json
from getpass import getpass

import requests


BASE_URL = "http://127.0.0.1:5000"


def send_request(method, endpoint, auth, data=None): # Надсилання HTTP-запиту та виведення відповіді
    try:
        response = requests.request(
            method=method,
            url=BASE_URL + endpoint,
            auth=auth,
            json=data,
            timeout=10
        )

        print(f"\nHTTP Status: {response.status_code}")
        print(json.dumps(response.json(), indent=4, ensure_ascii=False))

    except requests.exceptions.JSONDecodeError:
        print(response.text)

    except requests.exceptions.RequestException as error:
        print(f"Request error: {error}")


def input_item(): # Введення даних товару
    return {
        "name": input("Product name: "),
        "description": input("Description: "),
        "category": input("Category: "),
        "animal_type": input("Animal type: "),
        "price": input("Price (USD): "),
        "stock": int(input("Stock quantity: ")),
        "image_url": input("Image filename: ") or None
    }


def main():
    username = input("Username: ")
    password = getpass("Password: ")
    auth = (username, password)

    while True:
        print("\n--- HappyTails REST Client ---")
        print("1. View all products")
        print("2. View product by ID")
        print("3. Add product")
        print("4. Update product")
        print("5. Delete product")
        print("0. Exit")

        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                send_request("GET", "/items", auth)

            elif choice == "2":
                item_id = int(input("Product ID: "))
                send_request("GET", f"/items/{item_id}", auth)

            elif choice == "3":
                send_request("POST", "/items", auth, input_item())

            elif choice == "4":
                item_id = int(input("Product ID: "))
                send_request("PUT", f"/items/{item_id}", auth, input_item())

            elif choice == "5":
                item_id = int(input("Product ID: "))

                if input("Confirm deletion (yes/no): ").lower() == "yes":
                    send_request("DELETE", f"/items/{item_id}", auth)

            elif choice == "0":
                break

            else:
                print("Invalid menu option.")

        except ValueError:
            print("Invalid input. Please enter an integer.")


if __name__ == "__main__":
    main()