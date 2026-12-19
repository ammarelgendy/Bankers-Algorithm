# Printing helpers
def print_vector(name, vec):
    print(f"{name}: {vec}")


def print_tables(available, allocation, maximum, need):
    n = len(allocation)          # number of processes
    m = len(available)           # number of resource types
    res_names = [chr(ord('A') + j) for j in range(m)]   # A, B, C, ...
    header = " ".join(f"{r:>3}" for r in res_names)

    print(f"{'Process':<9}| {'Allocation':^{4*m}} | {'Maximum':^{4*m}} | {'Need':^{4*m}}")
    print(f"{'':<9}| {header} | {header} | {header}")
    for i in range(n):
        a = " ".join(f"{x:>3}" for x in allocation[i])
        mx = " ".join(f"{x:>3}" for x in maximum[i])
        nd = " ".join(f"{x:>3}" for x in need[i])
        print(f"{'P' + str(i):<9}| {a} | {mx} | {nd}")
    print_vector("Available", available)


# Core of the Banker's Algorithm
def calculate_need(maximum, allocation):
    """Need[i][j] = Maximum[i][j] - Allocation[i][j]"""
    return [[maximum[i][j] - allocation[i][j] for j in range(len(maximum[0]))]
            for i in range(len(maximum))]


def is_safe(available, allocation, need, show_steps=True):
    """
    Safety Algorithm.
    Work   = copy of Available
    Finish = [False] * n
    Repeat: find a process i with Finish[i] == False and Need[i] <= Work.
            If found: pretend it finishes -> Work += Allocation[i], Finish[i] = True.
            If none found: stop.
    Safe if all Finish[i] are True.
    """
    n = len(allocation)
    m = len(available)
    work = available[:]
    finish = [False] * n
    safe_sequence = []
    step = 1

    if show_steps:
        print("\nSafety Algorithm")
        print_vector("Initial Work", work)

    while len(safe_sequence) < n:
        found = False
        for i in range(n):
            if not finish[i]:
                can_run = all(need[i][j] <= work[j] for j in range(m))
                if show_steps:
                    sign = "<=" if can_run else "NOT <="
                    print(f"  Check P{i}: Need {need[i]} {sign} Work {work}")
                if can_run:
                    work = [work[j] + allocation[i][j] for j in range(m)]
                    finish[i] = True
                    safe_sequence.append(f"P{i}")
                    found = True
                    if show_steps:
                        print(f"Step {step}: P{i} can finish -> releases {allocation[i]}"
                              f" -> new Work = {work}")
                    step += 1
        if not found:
            break   # nobody else can run -> stop

    safe = all(finish)
    if show_steps:
        if safe:
            print(f"\nRESULT: System is SAFE. Safe sequence: < {', '.join(safe_sequence)} >")
        else:
            stuck = [f"P{i}" for i in range(n) if not finish[i]]
            print(f"\nRESULT: System is UNSAFE. These processes cannot finish: {stuck}")
    return safe, safe_sequence


# Test scenarios
def textbook_state():
    """Classic example (Silberschatz OS textbook): 5 processes, 3 resource types A, B, C."""
    available = [3, 3, 2]
    allocation = [[0, 1, 0],
                  [2, 0, 0],
                  [3, 0, 2],
                  [2, 1, 1],
                  [0, 0, 2]]
    maximum = [[7, 5, 3],
               [3, 2, 2],
               [9, 0, 2],
               [2, 2, 2],
               [4, 3, 3]]
    return available, allocation, maximum


def unsafe_state():
    """A small state where no process can finish -> UNSAFE."""
    available = [1, 0, 0]
    allocation = [[1, 0, 0],
                  [0, 1, 0],
                  [0, 0, 1]]
    maximum = [[3, 1, 0],
               [1, 3, 0],
               [0, 1, 3]]
    return available, allocation, maximum


def run_scenario(title, available, allocation, maximum):
    print(f"\n#{title}")
    need = calculate_need(maximum, allocation)
    print_tables(available, allocation, maximum, need)
    is_safe(available, allocation, need)


# Manual input
def read_row(prompt, m):
    while True:
        try:
            row = list(map(int, input(prompt).split()))
            if len(row) == m and all(x >= 0 for x in row):
                return row
        except ValueError:
            pass
        print(f"  Please enter {m} non-negative whole numbers separated by spaces.")


def read_int(prompt, low, high):
    while True:
        try:
            value = int(input(prompt))
            if low <= value <= high:
                return value
        except ValueError:
            pass
        print(f"  Please enter a whole number from {low} to {high}.")


def manual_mode():
    n = read_int("Number of processes: ", 1, 20)
    m = read_int("Number of resource types: ", 1, 10)
    available = read_row(f"Available ({m} numbers): ", m)
    allocation, maximum = [], []
    for i in range(n):
        allocation.append(read_row(f"Allocation of P{i}: ", m))
    for i in range(n):
        while True:
            row = read_row(f"Maximum of P{i}: ", m)
            if all(row[j] >= allocation[i][j] for j in range(m)):
                maximum.append(row)
                break
            print("  Maximum cannot be smaller than Allocation.")

    need = calculate_need(maximum, allocation)
    print_tables(available, allocation, maximum, need)
    is_safe(available, allocation, need)


# Main menu
def main():
    while True:
        print("\nBanker's Algorithm Step-by-Step Analyzer")
        print("1. Test 1: Textbook example (SAFE state)")
        print("2. Test 2: UNSAFE state")
        print("3. Enter my own data")
        print("0. Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            run_scenario("Test 1: Textbook example", *textbook_state())
        elif choice == "2":
            run_scenario("Test 2: Unsafe state", *unsafe_state())
        elif choice == "3":
            manual_mode()
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()