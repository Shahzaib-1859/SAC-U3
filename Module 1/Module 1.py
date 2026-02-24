"""
PROGRAMMING APPROACH:

This program uses procedural programming rather than OOP because:

• Single linear workflow with no need for multiple objects or persistent state.
• A main() function is sufficient to control execution from start to finish.
• Adding classes would introduce unnecessary complexity without functional benefit.

OOP CONCEPTS (NOT APPLICABLE):

Abstraction: Not used. No classes abstract complex operations.
Encapsulation: Not used. Data is not bundled within objects.
Generalisation: Not used. No reusable class templates.
Inheritance: Not used. No class hierarchies.

DATA TYPES:

Strings: Store patient names (text data requiring case-insensitive comparison).
Integers: Store age, heart rates, and hour counter (whole number medical values).

DATA STRUCTURES:

Lists: Store patient names loaded from CSV for validation checking.
List comprehension creates lowercase version for case-insensitive matching.

DATA SOURCE:

CSV file: External storage for patient names. DictReader parses structured data.

"""

import csv

def main():

    """
    Controls entire program flow with sequential validation steps.
    All input validation happens in this single function using while loops.
    """

    print("==========================================")
    print(" Automated Heart Rate Monitoring System")
    print(" Module 1: Heart Rate Trend Analyser")
    print("==========================================")
    print("Instructions:")
    print("• You must enter a patient name from the CSV file.")
    print("• Enter the patient's age (1–105).")
    print("• Enter the heart rate change per hour (1–50).")
    print("• Enter the maximum safe heart rate.\n")

    # Load patient names from CSV file
    # CSV chosen as data source for easy external patient list management

    csv_file = "Patients - Sheet1.csv"
    patients = []

    try:
        with open(csv_file, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Strip whitespace to handle formatting inconsistencies
                patients.append(row["patient_name"].strip())
    except FileNotFoundError:
        print(f"❌ Error: The file {csv_file} was not found.")
        return

    # Create lowercase list for case-insensitive validation
    # Preserves original capitalization while enabling flexible matching
    patients_lower = [p.lower() for p in patients]

    print("Available Patients:")
    for name in patients:
        print(f"- {name}")

    print("------------------------------------------")

    # Patient Name Validation
    # While loop repeats until valid input received (existence check)
    while True:
        patient_name_input = input("Please enter a patient name: ").strip()
        if patient_name_input.lower() in patients_lower:
            # Retrieve original capitalization from patients list
            patient_name = patients[
                patients_lower.index(patient_name_input.lower())
            ]
            break
        else:
            print("❌ Patient name not found. Please try again.\n")

    # Age Input and Validation
    # Type check (int conversion) and range check (1-105)
    while True:
        try:
            age = int(input("Please enter the patient's age: "))
            if 1 <= age <= 105:
                break
            else:
                print("❌ Age must be between 1 and 105.")
        except ValueError:
            # Type check fails if non-numeric input entered
            print("❌ Invalid input. Enter a numeric age.")

    # Current Heart Rate Input
    # Range check ensures physiologically realistic values (20-200 bpm)
    while True:
        try:
            current_hr = int(input("Please enter the current heart rate: "))
            if 20 <= current_hr <= 200:
                break
            else:
                print("❌ Current heart rate must be between 20 and 200 bpm.")
        except ValueError:
            print("❌ Invalid input. Enter a number.")

    # Hourly Heart Rate Change
    # Range restricted to 1-50 bpm per hour for realistic simulation
    while True:
        try:
            hr_change = int(input("Enter heart rate change per hour (1–50): "))
            if 1 <= hr_change <= 50:
                break
            else:
                print("❌ Heart rate change must be between 1 and 50 bpm per hour.")
        except ValueError:
            print("❌ Invalid input. Enter a whole number.")

    # Maximum Safe Heart Rate
    # Relational validation: must exceed current_hr and not exceed 220 bpm
    while True:
        try:
            max_hr = int(input("Enter the maximum safe heart rate: "))
            if current_hr < max_hr <= 220:
                break
            else:
                print(
                    "❌ Maximum safe heart rate must be greater than the current heart rate "
                    "and no higher than 220 bpm."
                )
        except ValueError:
            print("❌ Invalid input. Enter a number.")

    # Display validated data summary
    print(f"\nRetrieved Patient Data for {patient_name}:")
    print(f"• Current Heart Rate: {current_hr} bpm")
    print(f"• Heart Rate Change Rate: {hr_change} bpm per hour")
    print(f"• Maximum Safe Heart Rate: {max_hr} bpm")

    # 10-Hour Heart Rate Simulation
    # For loop iterates exactly 10 times (hours 1-10)
    # Break statement exits early if threshold exceeded
    print("\nHeart Rate Simulation Output:")
    print(f"(Maximum Safe Heart Rate: {max_hr} bpm)")
    print("+------+-------------------+")
    print("| Hour | Heart Rate  |")
    print("+------+-------------------+")

    heart_rate = current_hr

    for hour in range(1, 11):
        # Formula: new_heart_rate = current_heart_rate + heart_rate_change_rate
        # Accumulates change each iteration
        heart_rate = heart_rate + hr_change

        print(f"| {hour:<4} | {heart_rate:<17} |")

        # Selection structure: check if threshold exceeded
        if heart_rate > max_hr:
            print("+------+-------------------+")
            print("\n⚠️ ALERT:")
            print(
                f"At hour {hour}, the heart rate became {heart_rate} bpm, "
                f"which exceeds the maximum safe limit of {max_hr} bpm."
            )
            break
    else:
        # Else clause executes only if loop completes without break
        # Indicates all 10 hours passed without threshold breach
        print("+------+-------------------+")
        print("\n✅ Status:")
        print(
            f"Heart rate remained within the safe range "
            f"(maximum safe heart rate: {max_hr} bpm) "
            f"for all 10 hours."
        )

    print("\nThank you for using the Heart Rate Trend Analyser.")


if __name__ == "__main__":
    
    """
    Entry point that executes main() when script runs directly.
    """
    main()