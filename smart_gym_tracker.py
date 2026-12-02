"""
Smart Gym and Fitness Tracker System
Course : Computational Thinking and Programming (2026CSAE100)
Bennett University - School of Computer Science Engineering and Technology

A command-line application to log workouts, store them in a CSV file,
calculate training volume (Sets x Reps x Weight) and give simple
rule-based recovery recommendations.
"""

import csv
from datetime import date, datetime, timedelta

LOG_FILE = "workout_logs.csv"
FIELDS = ["Date", "Exercise", "Sets", "Reps", "Weight(kg)", "Volume(kg)"]

# Thresholds used by the rule-based advisor (average volume per session, kg)
LOW_VOLUME = 500
HIGH_VOLUME = 2500
MAX_CONSECUTIVE_DAYS = 4


# ---------------------------------------------------------------------------
# File handling
# ---------------------------------------------------------------------------
def init_csv():
    """Create the CSV file with a header row only if it does not exist yet."""
    try:
        with open(LOG_FILE, "x", newline="") as f:
            csv.writer(f).writerow(FIELDS)
    except FileExistsError:
        pass  # file already there, keep the old records


def read_records():
    """Return all stored workouts as a list of dictionaries."""
    init_csv()
    with open(LOG_FILE, newline="") as f:
        return list(csv.DictReader(f))


def save_record(record):
    """Append one workout dictionary to the CSV file."""
    init_csv()
    with open(LOG_FILE, "a", newline="") as f:
        csv.DictWriter(f, fieldnames=FIELDS).writerow(record)


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------
def get_positive_int(prompt):
    """Keep asking until the user enters a whole number greater than 0."""
    while True:
        try:
            value = int(input(prompt))
            if value <= 0:
                print("  Error: value must be greater than 0.")
                continue
            return value
        except ValueError:
            print("  Error: please enter a valid whole number.")


def get_weight(prompt):
    """Keep asking until the user enters a weight of 0 or more."""
    while True:
        try:
            value = float(input(prompt))
            if value < 0:
                print("  Error: weight cannot be negative.")
                continue
            return value
        except ValueError:
            print("  Error: please enter a valid number.")


def get_exercise_name(prompt):
    """Exercise name must not be empty."""
    while True:
        name = input(prompt).strip()
        if name:
            return name.title()
        print("  Error: exercise name cannot be empty.")


def format_number(x):
    """Show 20.0 as 20 but keep 22.5 as 22.5."""
    return str(int(x)) if float(x).is_integer() else str(round(float(x), 2))


# ---------------------------------------------------------------------------
# Core features
# ---------------------------------------------------------------------------
def log_workout():
    """Menu option 1 - take a workout from the user and store it."""
    print("\n--- Add Workout Session ---\n")
    exercise = get_exercise_name("Enter exercise name: ")
    sets = get_positive_int("Enter number of sets: ")
    reps = get_positive_int("Enter number of repetitions: ")
    weight = get_weight("Enter weight (kg): ")

    volume = sets * reps * weight
    save_record({
        "Date": str(date.today()),
        "Exercise": exercise,
        "Sets": sets,
        "Reps": reps,
        "Weight(kg)": format_number(weight),
        "Volume(kg)": format_number(volume),
    })
    print("\nWorkout session added successfully!")
    print(f"Training Volume: {sets} x {reps} x {format_number(weight)} "
          f"= {format_number(volume)} kg")


def view_records():
    """Menu option 2 - print every stored workout as a table."""
    print("\n--- Workout Records ---\n")
    records = read_records()
    if not records:
        print("No workouts recorded yet.")
        return

    print(f"{'Date':<12}{'Exercise':<20}{'Sets':>5}{'Reps':>6}"
          f"{'Weight(kg)':>12}{'Volume(kg)':>12}")
    print("-" * 67)
    for r in records:
        print(f"{r['Date']:<12}{r['Exercise']:<20}{r['Sets']:>5}{r['Reps']:>6}"
              f"{r['Weight(kg)']:>12}{r['Volume(kg)']:>12}")


def calculate_volume():
    """Menu option 3 - total training volume for one day or for all days."""
    print("\n--- Calculate Training Volume ---\n")
    records = read_records()
    if not records:
        print("No workouts recorded yet.")
        return

    day = input("Enter date (YYYY-MM-DD) or leave blank for all: ").strip()
    if day:
        try:
            datetime.strptime(day, "%Y-%m-%d")
        except ValueError:
            print("  Error: date must be in YYYY-MM-DD format.")
            return
        records = [r for r in records if r["Date"] == day]
        if not records:
            print(f"No workouts found for {day}.")
            return

    total = 0.0
    print("\nCalculation (for each exercise):")
    print("Sets x Reps x Weight = Volume")
    for r in records:
        vol = int(r["Sets"]) * int(r["Reps"]) * float(r["Weight(kg)"])
        total += vol
        print(f"{r['Exercise']}: {r['Sets']} x {r['Reps']} x "
              f"{r['Weight(kg)']} = {format_number(vol)} kg")

    label = day if day else "all recorded days"
    print(f"\nTotal training volume for {label}: {format_number(total)} kg")


def calculate_summary(days=7):
    """Return summary numbers for the last `days` days (default: one week)."""
    since = date.today() - timedelta(days=days - 1)
    recent = [r for r in read_records()
              if datetime.strptime(r["Date"], "%Y-%m-%d").date() >= since]

    total_volume = sum(float(r["Volume(kg)"]) for r in recent)
    sessions = len(recent)
    average = total_volume / sessions if sessions else 0
    training_days = sorted({r["Date"] for r in recent})
    return {
        "sessions": sessions,
        "total": total_volume,
        "average": average,
        "days": training_days,
    }


def consecutive_days(training_days):
    """Count how many days in a row (ending at the latest day) were trained."""
    if not training_days:
        return 0
    dates = [datetime.strptime(d, "%Y-%m-%d").date() for d in training_days]
    streak = 1
    for i in range(len(dates) - 1, 0, -1):
        if (dates[i] - dates[i - 1]).days == 1:
            streak += 1
        else:
            break
    return streak


def rule_based_advisor():
    """Menu option 4 - simple if/elif rules to suggest rest or adjustments."""
    print("\n--- Workout Recommendation ---\n")
    s = calculate_summary()
    if s["sessions"] == 0:
        print("No workouts in the last 7 days. Add a session to get advice.")
        return

    streak = consecutive_days(s["days"])
    print("Your recent workout summary:")
    print(f"Total workouts this week: {s['sessions']}")
    print(f"Total training volume: {format_number(s['total'])} kg")
    print(f"Average volume per session: {format_number(s['average'])} kg")

    print("\nAnalysis:")
    if s["average"] < LOW_VOLUME:
        level = "low"
        advice = "Try gradually increasing sets, reps or weight (progressive overload)."
    elif s["average"] <= HIGH_VOLUME:
        level = "moderate"
        advice = "Continue with your current routine."
    else:
        level = "high"
        advice = "Reduce volume slightly to avoid overtraining."
    print(f" * Your training volume is {level}.")
    print(f" * You have trained on {len(s['days'])} day(s) this week.")

    if streak >= MAX_CONSECUTIVE_DAYS:
        print(f" * You trained {streak} days in a row.")
        advice = "Take a rest day today to allow proper recovery and prevent fatigue."
    else:
        print(" * Your recovery trend looks good.")

    print(f"\nRecommendation:\n  {advice}")


# ---------------------------------------------------------------------------
# Main menu
# ---------------------------------------------------------------------------
def show_menu():
    print("\n=== Fitness Workout Tracker ===")
    print("Track Your Progress | Build a Healthier You\n")
    print("  1. Add Workout Session")
    print("  2. View Workout Records")
    print("  3. Calculate Training Volume")
    print("  4. Get Recommendations")
    print("  5. Exit")


def main():
    init_csv()
    actions = {
        "1": log_workout,
        "2": view_records,
        "3": calculate_volume,
        "4": rule_based_advisor,
    }
    while True:
        show_menu()
        choice = input("\nEnter your choice (1-5): ").strip()
        if choice == "5":
            print("\nThank you for using the tracker. Stay fit!")
            break
        if choice in actions:
            actions[choice]()
            input("\nPress Enter to return to main menu...")
        else:
            print("  Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()
