# Test cases for main.py
# Run with:  python test_cases.py
# Each line prints PASS or FAIL. All data is sample / simulated.

import os
from main import *

passed = 0
failed = 0


def check(name, condition):
    """Print PASS or FAIL and count the result."""
    global passed, failed
    if condition:
        passed = passed + 1
        print("PASS  " + name)
    else:
        failed = failed + 1
        print("FAIL  " + name)


def fresh():
    """A new list of 20 free pods."""
    return load_pods("pods.csv")


A = "S26CSEU0001"
B = "S26CSEU0002"
C = "S26CSEU0003"
D = "S26CSEU0004"
E = "S26CSEU0005"
F = "S26CSEU0006"
G = "S26CSEU0007"

print("--- 1. Loading files ---")
pods = fresh()
check("1.1 pods.csv loads 20 pods", len(pods) == 20)
check("1.2 missing file gives empty list", load_pods("no_such_file.csv") == [])
with open("temp_bad.csv", "w") as file:
    file.write("pod_id,floor,wing,kind,outlet,status,student,members,purpose,time\n")
    file.write("GL-1,Ground,Left,SINGLE,yes,BROKEN,,,,0\n")
check("1.3 unknown status gives empty list", load_pods("temp_bad.csv") == [])
with open("temp_bad.csv", "w") as file:
    file.write("pod_id,floor\nGL-1,Ground\n")
check("1.4 missing columns give empty list", load_pods("temp_bad.csv") == [])
os.remove("temp_bad.csv")

print("--- 2. Student ID ---")
check("2.1 S26CSEU3041 is valid", valid_id("S26CSEU3041"))
check("2.2 too short is invalid", not valid_id("S26CSEU"))
check("2.3 wrong first letter is invalid", not valid_id("X26CSEU3041"))
check("2.4 symbol is invalid", not valid_id("S26CSEU304#"))

print("--- 3. Reservation ---")
pods = fresh()
check("3.1 single booking is allowed", check_request(pods, [A], "SINGLE") == "OK")
book_pod(get_pod(pods, "GL-1"), [A], "Self study", 0)
check("3.2 pod becomes RESERVED", get_pod(pods, "GL-1")["status"] == "RESERVED")
check("3.3 same student cannot book again", check_request(pods, [A], "SINGLE") != "OK")
check("3.4 GD group of 2 refused", check_request(pods, [B, C], "GD") != "OK")
check("3.5 GD group of 3 allowed", check_request(pods, [B, C, D], "GD") == "OK")
check("3.6 GD group of 6 allowed", check_request(pods, [B, C, D, E, F, G], "GD") == "OK")
check("3.7 GD group of 7 refused", check_request(pods, [B, C, D, E, F, G, "S26CSEU0008"], "GD") != "OK")
check("3.8 repeated ID in group refused", check_request(pods, [B, C, C], "GD") != "OK")

print("--- 4. Alternate pod ---")
pods = fresh()
for pod_id in ["GR-1", "GR-2", "GR-3", "GR-4"]:
    book_pod(get_pod(pods, pod_id), ["S26SIM" + pod_id[-1] + "0000"], "Self study", 0)
alt = find_alternate(pods, "SINGLE", "Ground", "Right")
check("4.1 Ground-Right full: alternate is on the same floor", alt["floor"] == "Ground")
for pod_id in ["GL-1", "GL-2", "GL-3", "GL-4"]:
    book_pod(get_pod(pods, pod_id), ["S26SIM" + pod_id[-1] + "1111"], "Self study", 0)
alt = find_alternate(pods, "SINGLE", "Ground", "Right")
check("4.2 whole Ground floor full: alternate is on First floor", alt["floor"] == "First")
check("4.3 find_free returns None for a full zone", find_free(pods, "SINGLE", "Ground", "Right") is None)

print("--- 5. Check-in and 20-minute rule ---")
pods = fresh()
book_pod(get_pod(pods, "GL-1"), [A], "Self study", 0)
check("5.1 wrong student cannot check in", check_in(pods, "GL-1", B, 5) == "NO_BOOKING")
check("5.2 unknown pod", check_in(pods, "XX-9", A, 5) == "NO_POD")
check("5.3 check-in at 21 minutes is LATE", check_in(pods, "GL-1", A, 21) == "LATE")
check("5.4 late pod stays RESERVED", get_pod(pods, "GL-1")["status"] == "RESERVED")
check("5.5 check-in at exactly 20 minutes is OK", check_in(pods, "GL-1", A, 20) == "OK")
check("5.6 pod becomes OCCUPIED", get_pod(pods, "GL-1")["status"] == "OCCUPIED")

print("--- 6. Check-out and cancel ---")
pods = fresh()
book_pod(get_pod(pods, "GL-1"), [A], "Self study", 0)
check("6.1 cannot check out before check-in", check_out(pods, "GL-1", A, 5) == "NOT_CHECKED_IN")
check("6.2 wrong student cannot cancel", cancel(pods, "GL-1", B, 5) == "NO_BOOKING")
check("6.3 owner can cancel", cancel(pods, "GL-1", A, 5) == "OK")
check("6.4 cancelled pod is AVAILABLE", get_pod(pods, "GL-1")["status"] == "AVAILABLE")
book_pod(get_pod(pods, "GL-2"), [A], "Self study", 0)
check_in(pods, "GL-2", A, 5)
check("6.5 OCCUPIED pod cannot be cancelled", cancel(pods, "GL-2", A, 6) == "NO_BOOKING")
check("6.6 check-out after check-in works", check_out(pods, "GL-2", A, 30) == "OK")
check("6.7 checked-out pod is AVAILABLE", get_pod(pods, "GL-2")["status"] == "AVAILABLE")

print("--- 7. Ghost sweep ---")
pods = fresh()
book_pod(get_pod(pods, "GL-1"), [A], "Self study", 0)
book_pod(get_pod(pods, "GL-2"), [B], "Self study", 0)
check_in(pods, "GL-2", B, 5)
check("7.1 nothing is released at exactly 20 minutes", ghost_sweep(pods, 20) == [])
freed = ghost_sweep(pods, 21)
check("7.2 RESERVED pod older than 20 minutes is released", freed == ["GL-1"])
check("7.3 released pod is AVAILABLE", get_pod(pods, "GL-1")["status"] == "AVAILABLE")
check("7.4 OCCUPIED pod is never released", get_pod(pods, "GL-2")["status"] == "OCCUPIED")
book_pod(get_pod(pods, "GL-1"), [C], "Self study", 21)
check("7.5 freed pod can be booked again", get_pod(pods, "GL-1")["status"] == "RESERVED")

print("--- 8. Sample (simulated) data at T = 60 ---")
pods = load_pods("sample_data.csv")
check("8.1 sample data has 20 pods", len(pods) == 20)
check("8.2 Ground-Right is full (5 occupied)", zone_numbers(pods, "Ground", "Right") == (5, 0, 0, 5))
check("8.3 First-Right has 4 free", zone_numbers(pods, "First", "Right")[1] == 4)
freed = ghost_sweep(pods, 60)
check("8.4 sweep frees GL-4 and FL-2 only", freed == ["GL-4", "FL-2"])
check("8.5 FL-GD (10 minutes old) is kept", get_pod(pods, "FL-GD")["status"] == "RESERVED")

print()
print("Passed:", passed, " Failed:", failed)

if os.path.exists("log.txt"):
    os.remove("log.txt")      # the tests wrote lines in log.txt, remove them
