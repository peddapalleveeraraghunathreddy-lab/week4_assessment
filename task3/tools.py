
# Mock customer database

customers = {
    1: {
        "name": "Rahul",
        "plan": "Basic",
        "email": "rahul@example.com"
    },
    2: {
        "name": "Priya",
        "plan": "Premium",
        "email": "priya@example.com"
    },
    3: {
        "name": "Arjun",
        "plan": "Enterprise",
        "email": "arjun@example.com"
    }
}


# Function to retrieve customer details

def get_customer(customer_id):

    customer = customers.get(customer_id)

    if customer is None:
        return {
            "error": f"Customer {customer_id} not found"
        }

    return customer

if __name__ == "__main__":

    print("Customer 2:")
    print(get_customer(2))

    print("\nUnknown customer:")
    print(get_customer(99))