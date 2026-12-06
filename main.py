import json
import os
import time
import datetime
from datetime import date, timedelta
from zoneinfo import ZoneInfo

LOG_FILE = "study_log.json"
DEFAULT_TZ = ZoneInfo("America/New_York")

#Check for midnight crossover.
def is_it_tomorrow(last_checked_date: datetime.date, tz: ZoneInfo) -> bool:
    #Returns True if the current time in the given timezone has moved to the next day.
    current_now = datetime.datetime.now(tz)
    return current_now.date() > last_checked_date

def check_midnight_cutoff(
        start_dt: datetime.datetime | None,
        log: dict,
        tz: ZoneInfo = DEFAULT_TZ,
        save_to_disk: bool = True,
) -> datetime.datetime | None:
    #Checks if a running timer has crossed midnight.
    #If yes, logs study time up to 23:59:59 of the initial day, prints a prompt to user, and stops the timer.
    #Returns None if stopped, or the original start_dt if no crossover.
    if start_dt is None:
        return None

    if is_it_tomorrow(start_dt.date(), tz):
        #Stop the end of the session at 11:59:59 PM on the day the timer started
        cutoff_dt = datetime.datetime.combine(
            start_dt.date(), datetime.time(23, 59, 59), tzinfo=tz
        )
        elapsed = max(0.0, (cutoff_dt - start_dt).total_seconds())

        day_key = str(start_dt.date())
        log[day_key] = log.get(day_key, 0) + elapsed
        if save_to_disk:
            save_log(log)

        print(
            "\nIt is now the next day, the timer has stopped at 11:59:59. "
            "If you would like to continue studying, please select Option 1. Start Timer again.\n"
        )
        return None

    return start_dt

#Load saved study time (in seconds) for each day.
def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            return json.load(f)
    return {}

#Save study time to local file so it is retained after the program closes.
def save_log(log):
    with open(LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)

#Convert seconds into 'H hours, M minutes, S seconds' string for ease of reading
def format_time(total_seconds):
    total_seconds = int(total_seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours}h {minutes}m {seconds}s"

#Find the date of the most recent Sunday (today counts if it's Sunday).
def get_last_sunday(today):
    # weekday(): Monday = 0 ... Sunday = 6
    days_since_sunday = (today.weekday() + 1) % 7
    return today - timedelta(days=days_since_sunday)


def get_today_total(log):
    today = str(date.today())
    return log.get(today, 0)


def get_week_total(log):
    #Add up every day from Sunday until today.
    #Monday starts a new week, total goes back to 0.
    week_start = get_last_sunday(date.today())
    total = 0
    for day_text, seconds in log.items():
        day = date.fromisoformat(day_text)
        if day >= week_start:
            total += seconds
    return total


def show_totals(log):
    print()
    print(f"Today:     {format_time(get_today_total(log))}")
    print(f"This week: {format_time(get_week_total(log))}  (resets every Sunday at midnight)")
    print()


def main():
    log = load_log()
    start_time = None  #None means the timer is not running

    print("=== Study Time Tracker ===")
    show_totals(log)
    print("======Choose Option=====")

    while True:
        print("1. Start timer")
        print("2. Stop timer")
        print("3. Quit")
        choice = input("Choose an option: ")

        if choice == "1":
            if start_time is not None:
                print("Timer is already running\n")
            else:
                start_time = time.time()
                print(f"Timer started at {datetime.datetime.now()} Focus!\n")

        elif choice == "2":
            if start_time is None:
                print("Timer is not running. Start it first.\n")
            else:
                elapsed = time.time() - start_time
                start_time = None

                today = str(date.today())
                log[today] = log.get(today, 0) + elapsed
                save_log(log)

                print(f"Session length: {format_time(elapsed)}")
                show_totals(log)

        elif choice == "3":
            if start_time is not None:
                # Save the running session before quitting
                elapsed = time.time() - start_time
                today = str(date.today())
                log[today] = log.get(today, 0) + elapsed
                save_log(log)
                print(f"Timer stopped. Session length: {format_time(elapsed)}")
            print("Goodbye!")
            break

        else:
            print("Please enter 1, 2, or 3.\n")


if __name__ == "__main__":
    main()