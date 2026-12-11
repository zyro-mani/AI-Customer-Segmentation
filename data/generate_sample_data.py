"""
Script to generate realistic sample customer data for customer segmentation.
Generates 550 customer records with distinct behavioral patterns.
"""
import os
import random
import csv

# Set seed for reproducibility
random.seed(42)

FIRST_NAMES_MALE = [
    "Aarav", "Arun", "Aditya", "Rohan", "Vikram", "Rahul", "Siddharth", "Karthik",
    "Manish", "Varun", "Rajesh", "Amit", "Naveen", "Deepak", "Gaurav", "Suresh",
    "Sanjay", "Anil", "Manoj", "Pooja", "Harish", "Vivek", "Akash", "Praveen",
    "Ajay", "Kunal", "Alok", "Sunil", "Dinesh", "Sachin", "Vijay", "Ramesh",
    "Mukesh", "Pradeep", "Mahesh", "Ashok", "Vinod", "Hemant", "Chetan", "Santosh",
    "Ravi", "Mohit", "Girish", "Nilesh", "Sumit", "Abhishek", "Tarun", "Sandip",
    "Nitin", "Anand", "Dev", "Yash", "Ishaan", "Reyansh", "Vihaan", "Kabir", "Arjun"
]

FIRST_NAMES_FEMALE = [
    "Priya", "Ananya", "Sneha", "Kavya", "Divya", "Neha", "Pooja", "Ritu",
    "Shreya", "Deepika", "Meera", "Swati", "Aarti", "Sunita", "Anjali", "Tanvi",
    "Isha", "Roshni", "Bhavna", "Anita", "Geeta", "Rekha", "Kiran", "Nisha",
    "Sangeeta", "Monika", "Simran", "Preeti", "Radha", "Komal", "Vandana", "Shilpa",
    "Archana", "Madhu", "Usha", "Mamta", "Reena", "Sarita", "Alka", "Seema",
    "Meenakshi", "Juhi", "Rashmi", "Shruti", "Pallavi", "Vidya", "Suman", "Payal",
    "Diya", "Aadhya", "Saanvi", "Kiara", "Avani", "Myra", "Anika", "Tara", "Riya"
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Kumar", "Singh", "Reddy", "Nair", "Iyer",
    "Gupta", "Joshi", "Chopra", "Mehta", "Bhat", "Deshmukh", "Kulkarni", "Das",
    "Banerjee", "Mukherjee", "Chatterjee", "Roy", "Sen", "Bose", "Ghosh", "Dutta",
    "Menon", "Pillai", "Nambiar", "Shetty", "Hegde", "Rao", "Prasad", "Gowda",
    "Naidu", "Choudhury", "Mishra", "Pandey", "Tiwari", "Dubey", "Shukla", "Tripathi",
    "Agarwal", "Goel", "Bansal", "Mittal", "Singhal", "Garg", "Jindal", "Kapoor",
    "Malhotra", "Khanna", "Saxena", "Mathur", "Srivastava", "Sinha", "Bhattacharya"
]

CATEGORIES = [
    "Fashion", "Electronics", "Beauty", "Sports", "Home", "Books", "Grocery"
]

def generate_customer(cid: int, archetype: str) -> dict:
    customer_id = f"C{cid:03d}"

    # Gender selection
    g_rand = random.random()
    if g_rand < 0.48:
        gender = "Male"
        first_name = random.choice(FIRST_NAMES_MALE)
    elif g_rand < 0.96:
        gender = "Female"
        first_name = random.choice(FIRST_NAMES_FEMALE)
    else:
        gender = "Other"
        first_name = random.choice(FIRST_NAMES_MALE + FIRST_NAMES_FEMALE)

    last_name = random.choice(LAST_NAMES)
    name = f"{first_name} {last_name}"

    favorite_category = random.choice(CATEGORIES)

    # Behavioral archetypes create realistic distributions for future K-Means
    if archetype == "premium":
        age = random.randint(28, 58)
        income = round(random.uniform(70000, 180000), -2)
        total_spent = round(random.uniform(28000, 85000), 2)
        purchase_frequency = random.randint(20, 55)
        last_purchase_days = random.randint(1, 28)
    elif archetype == "regular":
        age = random.randint(22, 62)
        income = round(random.uniform(35000, 80000), -2)
        total_spent = round(random.uniform(9000, 26000), 2)
        purchase_frequency = random.randint(8, 20)
        last_purchase_days = random.randint(8, 85)
    elif archetype == "new":
        age = random.randint(18, 45)
        income = round(random.uniform(22000, 65000), -2)
        total_spent = round(random.uniform(800, 5500), 2)
        purchase_frequency = random.randint(1, 4)
        last_purchase_days = random.randint(1, 35)
    else:  # inactive
        age = random.randint(25, 65)
        income = round(random.uniform(30000, 95000), -2)
        total_spent = round(random.uniform(3000, 16000), 2)
        purchase_frequency = random.randint(2, 9)
        last_purchase_days = random.randint(120, 365)

    return {
        "customer_id": customer_id,
        "name": name,
        "age": age,
        "gender": gender,
        "income": income,
        "total_spent": total_spent,
        "purchase_frequency": purchase_frequency,
        "last_purchase_days": last_purchase_days,
        "favorite_category": favorite_category
    }

def generate_dataset(total_records: int = 550, output_path: str = None):
    if output_path is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        output_path = os.path.join(base_dir, "sample_customers.csv")

    # Proportion of archetypes
    # ~25% Premium, ~35% Regular, ~20% New, ~20% Inactive
    archetypes = (
        ["premium"] * int(total_records * 0.25) +
        ["regular"] * int(total_records * 0.35) +
        ["new"] * int(total_records * 0.20) +
        ["inactive"] * (total_records - int(total_records * 0.25) - int(total_records * 0.35) - int(total_records * 0.20))
    )
    random.shuffle(archetypes)

    records = []
    for i, arch in enumerate(archetypes, start=1):
        records.append(generate_customer(i, arch))

    fieldnames = [
        "customer_id", "name", "age", "gender", "income",
        "total_spent", "purchase_frequency", "last_purchase_days",
        "favorite_category"
    ]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"Generated {len(records)} customer records in {output_path}")
    return output_path

if __name__ == "__main__":
    generate_dataset()

