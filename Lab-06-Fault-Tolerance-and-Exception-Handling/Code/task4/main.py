import os
import primary
import recovery
STUDENTS = [("S001", 172), ("S002", 95), ("S003", 140), ("S004", 188), ("S005", 76),
    ("S006", 120), ("S007", 99), ("S008", 165), ("S009", 54), ("S010", 134),
    ("S011", 181), ("S012", 102), ("S013", 88), ("S014", 150), ("S015", 195),
    ("S016", 110), ("S017", 67), ("S018", 143), ("S019", 123), ("S020", 91),]
MAX_RECOVERIES = 50    # safety limit so a permanent bug cannot loop forever
def show_results(state, failures):
    print("\n" + "=" * 45)
    print(f"{'ID':<8}{'Marks':>8}{'Percent':>12}{'Status':>10}")
    print("-" * 45)
    for r in state["results"]:
        print(f"{r['id']:<8}{r['marks']:>8}{r['percentage']:>11.2f}%{r['status']:>10}")
    processed = state["processed"]
    average = state["total_percentage"] / processed if processed else 0
    ids = [r["id"] for r in state["results"]]
    print("=" * 45)
    print("FINAL RESULTS")
    print(f"Total students processed : {processed}")
    print(f"Passed students          : {state['passed']}")
    print(f"Failed students          : {state['failed']}")
    print(f"Class average            : {average:.2f}%")
    print(f"Failures recovered from  : {failures}")
    print(f"Duplicate records        : {'none' if len(ids) == len(set(ids)) else 'FOUND'}")
    print("=" * 45)
def main():
    if os.path.exists(recovery.CHECKPOINT_FILE):
        os.remove(recovery.CHECKPOINT_FILE)
    state = recovery.new_state()
    recovery.save_checkpoint(state)
    failures = 0
    try:
        while state["processed"] < len(STUDENTS):
            try:
                state = primary.run_primary(STUDENTS, state)
            except Exception as e:
                failures += 1
                print(f"\n[MAIN] FAILURE #{failures} detected: {e}")
                if failures > MAX_RECOVERIES:
                    print("[MAIN] Too many failures. Stopping.")
                    break
                print("[MAIN] Transferring control to recovery module...")
                state = recovery.recover()      # restore the last saved checkpoint
                print("[MAIN] Control returned to primary module.\n")
    finally:
        print("\n[MAIN] Processing loop finished.")
    show_results(state, failures)
if __name__ == "__main__":
    main()
