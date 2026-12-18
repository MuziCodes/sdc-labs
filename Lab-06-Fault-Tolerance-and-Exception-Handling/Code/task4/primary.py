import random
from recovery import save_checkpoint
MAX_MARKS = 200             # each student's marks are out of 200
PASS_PERCENTAGE = 50        # 50% or more is a pass
FAIL_PROBABILITY = 0.2      # 20% chance of a simulated crash per record
class PrimaryFailure(Exception):
    pass
def process_student(student_id, marks):
    percentage = round(marks / MAX_MARKS * 100, 2)
    status = "PASS" if percentage >= PASS_PERCENTAGE else "FAIL"
    return {"id": student_id, "marks": marks, "percentage": percentage, "status": status}
def run_primary(students, state):
    for index in range(state["processed"], len(students)):
        student_id, marks = students[index]
        record = process_student(student_id, marks)
        if random.random() < FAIL_PROBABILITY:
            raise PrimaryFailure(f"Primary module crashed while processing {student_id}")
        state["results"].append(record)
        state["processed"] += 1
        state["total_percentage"] += record["percentage"]
        if record["status"] == "PASS":
            state["passed"] += 1
        else:
            state["failed"] += 1
        save_checkpoint(state)
        print(f"[PRIMARY] Record {state['processed']:2}/{len(students)} done: "
              f"{student_id}  {record['percentage']:6.2f}%  {record['status']}")
    return state
