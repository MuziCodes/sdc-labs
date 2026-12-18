class NegativeNumberError(Exception):
    pass
def read_integer(prompt="Enter a non-negative integer: ", max_attempts=3):
    for attempt in range(1, max_attempts + 1):
        try:
            text = input(prompt).strip()
            number = int(text)
            if number < 0:
                raise NegativeNumberError(f"{number} is a negative number.")
        except NegativeNumberError as e:
            print(f"Error: {e} Only zero or positive numbers are allowed.")
        except ValueError:
            print("Error: Invalid input. Please enter a whole number "
                  "(no letters, symbols or decimals).")
        except EOFError:
            print("Error: No input available.")
            return None
        else:
            return number
        remaining = max_attempts - attempt
        if remaining > 0:
            print(f"Attempts left: {remaining}\n")
    print(f"Too many invalid attempts ({max_attempts}). Giving up.")
    return None
if __name__ == "__main__":
    value = read_integer()
    if value is None:
        print("No valid number was entered.")
    else:
        print(f"You entered a valid number: {value}")
