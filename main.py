import csv

GRACE = 20        # minutes a student has to check in
MIN_GROUP = 3     # smallest group for a GD room
MAX_GROUP = 6     # biggest group for a GD room

FIELDS = ["pod_id", "floor", "wing", "kind", "outlet", "status",
          "student", "members", "purpose", "time"]
ZONES = [("Ground", "Left"), ("Ground", "Right"),
         ("First", "Left"), ("First", "Right")]
PURPOSES = ["Exam preparation", "Assignment work", "Project work", "Self study"]

# counters used by the dashboard
counts = {"booked": 0, "checkins": 0, "ghosts": 0}


# files
def load_pods(filename):
    """Read a CSV file and return a list of pod dictionaries."""
    pods = []
    try:
        with open(filename, "r") as file:
            reader = csv.DictReader(file)
            for row in reader:
                row["time"] = int(row["time"])
                if row["status"] not in ["AVAILABLE", "RESERVED", "OCCUPIED"]:
                    raise ValueError
                pods.append(row)
    except FileNotFoundError:
        print("File not found:", filename)
        return []
    except (KeyError, ValueError, TypeError):
        print("File", filename, "has wrong columns or wrong data.")
        return []
    return pods


def save_pods(pods, filename):
    """Write the pod list to a CSV file."""
    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        for pod in pods:
            writer.writerow(pod)


def write_log(now, message):
    """Add one line to log.txt."""
    with open("log.txt", "a") as file:
        file.write("T=" + str(now) + " min | " + message + "\n")


# small helper function
def valid_id(student_id):
    """Example of a valid ID: S26CSEU3041 (11 characters, starts with S)."""
    if len(student_id) == 11 and student_id[0] == "S" and student_id.isalnum():
        return True
    return False


def get_pod(pods, pod_id):
    for pod in pods:
        if pod["pod_id"] == pod_id:
            return pod
    return None


def clear_pod(pod):
    pod["status"] = "AVAILABLE"
    pod["student"] = ""
    pod["members"] = ""
    pod["purpose"] = ""
    pod["time"] = 0


def has_booking(pods, student_id):
    """True if the student is already in a RESERVED or OCCUPIED pod."""
    for pod in pods:
        if pod["status"] != "AVAILABLE":
            if student_id in pod["members"].split(";"):
                return True
    return False


def zone_numbers(pods, floor, wing):
    """Return total, free, reserved, occupied pods of one zone."""
    total = 0
    free = 0
    reserved = 0
    occupied = 0
    for pod in pods:
        if pod["floor"] == floor and pod["wing"] == wing:
            total = total + 1
            if pod["status"] == "AVAILABLE":
                free = free + 1
            elif pod["status"] == "RESERVED":
                reserved = reserved + 1
            else:
                occupied = occupied + 1
    return total, free, reserved, occupied


# reservation
def check_request(pods, members, kind):
    """Check the rules. Return "OK" or an error message."""
    if kind == "GD":
        if len(members) < MIN_GROUP:
            return "A GD room needs at least 3 students."
        if len(members) > MAX_GROUP:
            return "A GD room can hold at most 6 students."
    for student_id in members:
        if members.count(student_id) > 1:
            return student_id + " was entered twice."
        if has_booking(pods, student_id):
            return student_id + " already has a booking."
    return "OK"


def find_free(pods, kind, floor, wing):
    """First free pod of this kind in the chosen zone."""
    for pod in pods:
        if (pod["floor"] == floor and pod["wing"] == wing
                and pod["kind"] == kind and pod["status"] == "AVAILABLE"):
            return pod
    return None


def find_alternate(pods, kind, floor, wing):
    """Free pod in another wing. Same floor first, then the other floor."""
    for pod in pods:
        if (pod["floor"] == floor and pod["wing"] != wing
                and pod["kind"] == kind and pod["status"] == "AVAILABLE"):
            return pod
    for pod in pods:
        if (pod["floor"] != floor and pod["kind"] == kind
                and pod["status"] == "AVAILABLE"):
            return pod
    return None


def book_pod(pod, members, purpose, now):
    pod["status"] = "RESERVED"
    pod["student"] = members[0]
    pod["members"] = ";".join(members)
    pod["purpose"] = purpose
    pod["time"] = now
    counts["booked"] = counts["booked"] + 1
    write_log(now, "RESERVED " + pod["pod_id"] + " for " + members[0])


# check in, check out, cancel, sweep 
def check_in(pods, pod_id, student_id, now):
    """Return OK, LATE, NO_POD or NO_BOOKING."""
    pod = get_pod(pods, pod_id)
    if pod is None:
        return "NO_POD"
    if pod["status"] != "RESERVED" or student_id not in pod["members"].split(";"):
        return "NO_BOOKING"
    if now - pod["time"] <= GRACE:        # exactly 20 minutes is still allowed
        pod["status"] = "OCCUPIED"
        counts["checkins"] = counts["checkins"] + 1
        write_log(now, "CHECK-IN " + pod_id + " by " + student_id)
        return "OK"
    return "LATE"


def check_out(pods, pod_id, student_id, now):
    """Only an OCCUPIED pod can be checked out. Return OK, NO_POD, NO_BOOKING or NOT_CHECKED_IN."""
    pod = get_pod(pods, pod_id)
    if pod is None:
        return "NO_POD"
    if pod["status"] == "AVAILABLE" or student_id not in pod["members"].split(";"):
        return "NO_BOOKING"
    if pod["status"] == "RESERVED":
        return "NOT_CHECKED_IN"
    clear_pod(pod)
    write_log(now, "CHECK-OUT " + pod_id + " by " + student_id)
    return "OK"


def cancel(pods, pod_id, student_id, now):
    """Cancel a RESERVED pod. Return OK, NO_POD or NO_BOOKING."""
    pod = get_pod(pods, pod_id)
    if pod is None:
        return "NO_POD"
    if pod["status"] != "RESERVED" or student_id not in pod["members"].split(";"):
        return "NO_BOOKING"
    clear_pod(pod)
    write_log(now, "CANCELLED " + pod_id + " by " + student_id)
    return "OK"


def ghost_sweep(pods, now):
    """Free every RESERVED pod older than 20 minutes. Return the list of freed pod IDs."""
    freed = []
    for pod in pods:
        if pod["status"] == "RESERVED" and now - pod["time"] > GRACE:
            freed.append(pod["pod_id"])
            write_log(now, "GHOST RELEASED " + pod["pod_id"] + " (" + pod["student"] + ")")
            clear_pod(pod)
            counts["ghosts"] = counts["ghosts"] + 1
    return freed


# showing information
def show_pods(pods, now):
    print("-" * 62)
    print("Pod".ljust(8) + "Zone".ljust(14) + "Type".ljust(8) + "Status".ljust(11) + "Student".ljust(12) + "Note")
    print("-" * 62)
    for pod in pods:
        note = ""
        if pod["status"] == "RESERVED":
            note = "booked " + str(now - pod["time"]) + " min ago"
        print(pod["pod_id"].ljust(8) + (pod["floor"] + "-" + pod["wing"]).ljust(14)
              + pod["kind"].ljust(8) + pod["status"].ljust(11) + pod["student"].ljust(12) + note)
    print("-" * 62)


def dashboard(pods):
    """Show pods per zone, utilisation % and a short analysis."""
    print("-" * 62)
    print("Zone".ljust(14) + "Total".rjust(6) + "Free".rjust(6) + "Reserved".rjust(10)
          + "Occupied".rjust(10) + "Use %".rjust(8))
    print("-" * 62)
    all_total = 0
    all_used = 0
    busiest = ""
    emptiest = ""
    highest = -1
    lowest = 101
    for zone in ZONES:
        total, free, reserved, occupied = zone_numbers(pods, zone[0], zone[1])
        percent = round((reserved + occupied) / total * 100, 1)
        name = zone[0] + "-" + zone[1]
        print(name.ljust(14) + str(total).rjust(6) + str(free).rjust(6)
              + str(reserved).rjust(10) + str(occupied).rjust(10) + str(percent).rjust(8))
        all_total = all_total + total
        all_used = all_used + reserved + occupied
        if percent > highest:
            highest = percent
            busiest = name
        if percent < lowest:
            lowest = percent
            emptiest = name
    print("-" * 62)
    print("Overall use :", round(all_used / all_total * 100, 1), "%")
    print("Busiest zone:", busiest, "(" + str(highest) + " %)")
    print("Emptiest zone:", emptiest, "(" + str(lowest) + " %)")
    print("Bookings made:", counts["booked"], "| Check-ins:", counts["checkins"],
          "| Ghost reservations released:", counts["ghosts"])
    if counts["booked"] > 0:
        print("Ghost rate:", round(counts["ghosts"] / counts["booked"] * 100, 1), "%")
    print("-" * 62)


# asking the user 
def ask_id(prompt):
    while True:
        student_id = input(prompt).strip().upper()
        if valid_id(student_id):
            return student_id
        print("Wrong ID. Example: S26CSEU3041 (11 characters, starts with S).")


def ask_zone():
    print("Zones: 1 Ground-Left  2 Ground-Right  3 First-Left  4 First-Right")
    while True:
        choice = input("Choose zone (1-4): ").strip()
        if choice in ["1", "2", "3", "4"]:
            return ZONES[int(choice) - 1]
        print("Please enter 1, 2, 3 or 4.")


def ask_purpose():
    print("Purpose: 1 Exam preparation  2 Assignment work  3 Project work  4 Self study")
    while True:
        choice = input("Choose purpose (1-4): ").strip()
        if choice in ["1", "2", "3", "4"]:
            return PURPOSES[int(choice) - 1]
        print("Purpose is required. Please enter 1, 2, 3 or 4.")


def ask_group():
    while True:
        text = input("How many students in the group? ").strip()
        if text.isdigit() and int(text) >= 1:
            break
        print("Please enter a whole number.")
    members = []
    for number in range(int(text)):
        members.append(ask_id("  ID of student " + str(number + 1) + ": "))
    return members


def reserve_menu(pods, now):
    print("Type: 1 Single pod  2 GD room")
    choice = input("Choose type (1-2): ").strip()
    if choice == "1":
        kind = "SINGLE"
    elif choice == "2":
        kind = "GD"
    else:
        print("Wrong choice.")
        return
    floor, wing = ask_zone()
    if kind == "SINGLE":
        members = [ask_id("Student ID: ")]
    else:
        members = ask_group()
    message = check_request(pods, members, kind)
    if message != "OK":
        print("[Not allowed]", message)
        return
    purpose = ask_purpose()
    pod = find_free(pods, kind, floor, wing)
    if pod is None:
        print("[Full]", floor + "-" + wing, "has no free", kind, "pod.")
        pod = find_alternate(pods, kind, floor, wing)
        if pod is None:
            print("[Sorry] No", kind, "pod is free anywhere in the LRC.")
            return
        print("[Suggestion] Pod", pod["pod_id"], "is free in", pod["floor"] + "-" + pod["wing"])
        answer = input("Take it? (yes/no): ").strip().lower()
        if answer != "yes":
            print("Reservation cancelled.")
            return
    book_pod(pod, members, purpose, now)
    print("[Reserved] Pod", pod["pod_id"], "for", members[0], "(" + str(len(members)) + " student(s))")
    print("Outlet:", pod["outlet"], "| Purpose:", purpose)
    print("Check in before T =", now + GRACE, "min, or the pod will be released.")


def action_menu(pods, now, action, name):
    """Used for check in, check out and cancel: they all ask the same two questions."""
    pod_id = input("Pod ID: ").strip().upper()
    student_id = ask_id("Student ID: ")
    result = action(pods, pod_id, student_id, now)
    if result == "OK":
        print("[Done]", name, "successful for pod", pod_id)
    elif result == "LATE":
        print("[Denied] More than 20 minutes passed. Run the ghost sweep.")
    elif result == "NOT_CHECKED_IN":
        print("[Denied] Pod is only RESERVED. Check in first or cancel it.")
    elif result == "NO_POD":
        print("[Error] That pod does not exist.")
    else:
        print("[Error] No matching booking for this student on that pod.")


def move_clock(now):
    text = input("Minutes to move the clock forward: ").strip()
    if text.isdigit():
        return now + int(text)
    print("Please enter a whole number (0 or more).")
    return now


def load_sample(pods, now):
    """Load the simulated demo data (library at T = 60 min)."""
    sample = load_pods("sample_data.csv")
    if len(sample) == 0:
        return pods, now
    counts["booked"] = 0
    counts["checkins"] = 0
    counts["ghosts"] = 0
    for pod in sample:
        if pod["status"] != "AVAILABLE":
            counts["booked"] = counts["booked"] + 1
        if pod["status"] == "OCCUPIED":
            counts["checkins"] = counts["checkins"] + 1
    print("Sample (simulated) data loaded. Clock set to T = 60 min.")
    return sample, 60


# main program 
def main():
    pods = load_pods("pods.csv")
    if len(pods) == 0:
        print("Could not load pods.csv. Keep it in the same folder as main.py.")
        return
    now = 0
    print("Smart LRC Study Pod & Discussion Room Allocator")
    print("(Sample data. Time is simulated in minutes.)")

    while True:
        print()
        print("===== MENU  (T =", now, "min) =====")
        print("1 View all pods        6 Cancel a reservation")
        print("2 Dashboard            7 Ghost sweep")
        print("3 Reserve a pod        8 Move the clock")
        print("4 Check in             9 Load sample data")
        print("5 Check out            0 Save and exit")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            show_pods(pods, now)
        elif choice == "2":
            dashboard(pods)
        elif choice == "3":
            reserve_menu(pods, now)
        elif choice == "4":
            action_menu(pods, now, check_in, "Check-in")
        elif choice == "5":
            action_menu(pods, now, check_out, "Check-out")
        elif choice == "6":
            action_menu(pods, now, cancel, "Cancellation")
        elif choice == "7":
            freed = ghost_sweep(pods, now)
            if len(freed) == 0:
                print("No ghost reservations found.")
            else:
                print("Released", len(freed), "ghost reservation(s):", ", ".join(freed))
        elif choice == "8":
            now = move_clock(now)
        elif choice == "9":
            pods, now = load_sample(pods, now)
        elif choice == "0":
            save_pods(pods, "saved_status.csv")
            print("Status saved in saved_status.csv. Goodbye.")
            break
        else:
            print("Wrong choice. Enter a number from the menu.")


if __name__ == "__main__":
    main()
