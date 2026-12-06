import json
from getpass import getpass

import requests

BASE_URL = "http://127.0.0.1:5000"

class HappyTailsClient:

    def __init__(self, username, password):
        self.session = requests.Session()
        self.session.auth = (username, password)

    def send_request(self, method, endpoint, data=None):
        try:
            response = self.session.request(
                method=method,
                url=f"{BASE_URL}{endpoint}",
                json=data,
                timeout=10
            )

            print(f"\nHTTP Status: {response.status_code}")

            try:
                print(json.dumps(response.json(), indent=4,
                                 ensure_ascii=False))
            except ValueError:
                print(response.text)

            return response

        except requests.exceptions.RequestException as error:
            print(f"Connection error: {error}")
            return None

    def get_items(self):
        return self.send_request("GET", "/items")

    def get_item(self, item_id):
        return self.send_request("GET", f"/items/{item_id}")

    def add_item(self, data):
        return self.send_request("POST", "/items", data)

    def update_item(self, item_id, data):
        return self.send_request("PUT", f"/items/{item_id}", data)

    def delete_item(self, item_id):
        return self.send_request("DELETE", f"/items/{item_id}")

    def replace_catalog(self, data):
        return self.send_request("PUT", "/items", data)

    def delete_catalog(self):
        return self.send_request("DELETE", "/items")

    def close(self):
        self.session.close()


def input_item():
    return {
        "name": input("Product name: "),
        "description": input("Description: "),
        "category": input("Category: "),
        "animal_type": input("Animal type: "),
        "price": float(input("Price (USD): ")),
        "stock": int(input("Stock quantity: ")),
        "image_url": input("Image filename: ") or None
    }


def show_menu():
    print("\n" + "=" * 45)
    print("         HAPPYTAILS REST API CLIENT")
    print("=" * 45)
    print("1. View all products")
    print("2. View product by ID")
    print("3. Add a new product")
    print("4. Update a product")
    print("5. Delete a product")
    print("6. Replace product catalog")
    print("7. Delete product catalog")
    print("0. Exit")
    print("=" * 45)


def main():
    print("=" * 45)
    print("      WELCOME TO HAPPYTAILS PET STORE")
    print("=" * 45)

    username = input("Username: ")
    password = getpass("Password: ")

    client = HappyTailsClient(username, password)

    try:
        response = client.get_items()

        if response is None or response.status_code != 200:
            print("Authentication or connection failed.")
            return

        print(f"\nSuccessfully authenticated as {username}")

        while True:
            show_menu()
            choice = input("Enter your choice: ")

            try:
                if choice == "1":
                    client.get_items()

                elif choice == "2":
                    item_id = int(input("Product ID: "))
                    client.get_item(item_id)

                elif choice == "3":
                    client.add_item(input_item())

                elif choice == "4":
                    item_id = int(input("Product ID: "))
                    client.update_item(item_id, input_item())

                elif choice == "5":
                    item_id = int(input("Product ID: "))

                    if input("Confirm deletion (yes/no): ").lower() == "yes":
                        client.delete_item(item_id)

                elif choice == "6":
                    if input("Replace entire catalog (yes/no): ").lower() == "yes":
                        count = int(input("Number of products: "))

                        if count < 1:
                            print("Enter a positive number.")
                            continue

                        products = []

                        for i in range(count):
                            print(f"\nProduct {i + 1}")
                            products.append(input_item())

                        client.replace_catalog(products)

                elif choice == "7":
                    if input("Delete entire catalog (yes/no): ").lower() == "yes":
                        client.delete_catalog()

                elif choice == "0":
                    print("Thank you for using HappyTails!")
                    break

                else:
                    print("Invalid menu option.")

            except ValueError:
                print("Invalid input. Please check the entered values.")

    finally:
        client.close()


if __name__ == "__main__":
    main()
