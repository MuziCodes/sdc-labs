# SCD-Labs — CSE-301 Software Construction and Development

**Student:** Muzammil Ahmed (`24sp-038-se`)  
**University:** UIT University — Department of Computer Science  
**Term:** Fall 2026  

## Repository Structure

| Lab | Directory | Topic | `temu-clone` Traceability |
| :--- | :--- | :--- | :--- |
| 01 | [`Lab-01-Introduction/`](./Lab-01-Introduction/) | Introduction & Requirement Gathering | Foundation for temu-clone product requirements. |
| 02 | [`Lab-02-Requirement-Elicitation/`](./Lab-02-Requirement-Elicitation/) | Project Planning & Requirement Elicitation | Guides milestone planning in temu-clone. |
| 03 | [`Lab-03-System-Modeling/`](./Lab-03-System-Modeling/) | System Modeling & OOP Paradigms | Domain modeling extended in temu-clone/backend/domain/. |
| 04 | [`Lab-04-Functional-Programming/`](./Lab-04-Functional-Programming/) | Functional Programming in Python | Applied in temu-clone pricing & catalog pipelines. |
| 05 | [`Lab-05-Static-Analysis-and-Refactoring/`](./Lab-05-Static-Analysis-and-Refactoring/) | Static Analysis & Refactoring | Same 4 static gates configured in temu-clone quality suite. |
| 06 | [`Lab-06-Fault-Tolerance-and-Exception-Handling/`](./Lab-06-Fault-Tolerance-and-Exception-Handling/) | Fault Tolerance & Exception Handling | Patterns reused in temu-clone resilience modules. |
| 07 | [`Lab-07-Concurrent-Programming/`](./Lab-07-Concurrent-Programming/) | Concurrent Programming | Task 4 & 5 align with temu-clone/backend/concurrency/. |
| 08 | [`Lab-08-Abstract-Data-Types/`](./Lab-08-Abstract-Data-Types/) | Abstract Data Types (ADTs) | Tasks 2 & 3 directly reuse temu-clone/backend/adt/. |
| 09 | [`Lab-09-Test-Driven-Development/`](./Lab-09-Test-Driven-Development/) | Test-Driven Development & Unit Testing | Task 4 directly reuses temu-clone/backend/domain/cart.py. |
| 10 | [`Lab-10-AI-GUI-Development/`](./Lab-10-AI-GUI-Development/) | GUI Development using AI | Reuses temu-clone's FastAPI + Vanilla ES Modules pattern. |
| 11 | [`Lab-11-Git-and-GitHub/`](./Lab-11-Git-and-GitHub/) | Git & GitHub Repository Management | Inspects temu-clone's 9 merged feature branches & v1.0/v1.1 tags. |

## Verification
Run the automated builder/verifier and Lab 11 unit tests from the workspace root:

```bash
temu-clone/.venv/bin/python "MY SDC LABS/lab 11/build_and_verify_repo.py"
temu-clone/.venv/bin/python -m unittest discover -s "MY SDC LABS/lab 11" -v
```
