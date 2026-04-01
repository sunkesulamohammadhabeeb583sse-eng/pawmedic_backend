from datetime import datetime, timedelta

def calculate_vaccination_schedule(dob_str):
    """
    Calculate the vaccination schedule based on Date of Birth.
    DOB format: YYYY-MM-DD
    """
    try:
        if isinstance(dob_str, str):
            dob = datetime.strptime(dob_str, '%Y-%m-%d')
        elif isinstance(dob_str, datetime):
            dob = dob_str
        else:
            return []
    except ValueError:
        return []

    schedule = [
        {"name": "First Vaccine (DHPP)", "weeks": 6, "description": "Core vaccination for Distemper, Hepatitis, Parvovirus, and Parainfluenza."},
        {"name": "Booster 1", "weeks": 9, "description": "Follow-up DHPP booster."},
        {"name": "Booster 2", "weeks": 12, "description": "Final DHPP puppy booster."},
        {"name": "Rabies", "weeks": 16, "description": "Mandatory rabies vaccination (usually 14-16 weeks)."},
        {"name": "Annual Booster", "weeks": 52, "description": "Yearly booster to maintain immunity."}
    ]

    calculated_schedule = []
    for item in schedule:
        due_date = dob + timedelta(weeks=item["weeks"])
        calculated_schedule.append({
            "name": item["name"],
            "due_date": due_date.strftime('%Y-%m-%d'),
            "description": item["description"]
        })

    return calculated_schedule
