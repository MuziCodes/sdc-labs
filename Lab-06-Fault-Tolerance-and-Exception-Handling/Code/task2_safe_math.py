import math
from functools import wraps
class UnderflowError(ArithmeticError):
    pass
def safe_operation(func):
    @wraps(func)
    def wrapper(*args):
        try:
            result = func(*args)
            if isinstance(result, float):
                if math.isinf(result):
                    raise OverflowError
                if math.isnan(result):
                    raise ValueError("Result is not a number")
            return result
        except ZeroDivisionError:
            return "Error: Cannot divide by zero"
        except OverflowError:
            return "Error: Result is too large (overflow)"
        except UnderflowError:
            return "Error: Result is too small (underflow)"
        except TypeError as e:
            return f"Error: {e}"
        except ValueError as e:
            return f"Error: {e}"
        except Exception as e:
            return f"Error: Unexpected problem - {e}"
    return wrapper
def _check_numbers(*values):
    for v in values:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError(f"Invalid input {v!r}: numbers are required")
def _check_underflow(result, *inputs):
    if result == 0 and all(x != 0 for x in inputs):
        raise UnderflowError
@safe_operation
def safe_add(a, b):
    _check_numbers(a, b)
    return a + b
@safe_operation
def safe_subtract(a, b):
    _check_numbers(a, b)
    return a - b
@safe_operation
def safe_multiply(a, b):
    _check_numbers(a, b)
    result = a * b
    _check_underflow(result, a, b)
    return result
@safe_operation
def safe_divide(a, b):
    _check_numbers(a, b)
    result = a / b
    _check_underflow(result, a)
    return result
@safe_operation
def safe_floor_divide(a, b):
    _check_numbers(a, b)
    return a // b
@safe_operation
def safe_modulus(a, b):
    _check_numbers(a, b)
    return a % b
@safe_operation
def safe_power(base, exponent):
    _check_numbers(base, exponent)
    if base == 0 and exponent < 0:
        raise ZeroDivisionError
    try:
        result = math.pow(base, exponent)
    except ValueError:
        raise ValueError("Can't raise a negative number to a fractional power")
    _check_underflow(result, base)
    return result
@safe_operation
def safe_sqrt(x):
    _check_numbers(x)
    if x < 0:
        raise ValueError("Cannot take square root of negative number")
    return math.sqrt(x)
@safe_operation
def safe_log(x):
    _check_numbers(x)
    if x <= 0:
        raise ValueError("Cannot take logarithm of zero or a negative number")
    return math.log(x)
@safe_operation
def safe_factorial(n):
    _check_numbers(n)
    if not isinstance(n, int):
        raise TypeError("Factorial requires a whole number")
    if n < 0:
        raise ValueError("Cannot take factorial of a negative number")
    if n > 170:
        raise OverflowError
    return math.factorial(n)
@safe_operation
def safe_average(numbers):
    if not isinstance(numbers, (list, tuple)):
        raise TypeError("Average requires a list of numbers")
    if len(numbers) == 0:
        raise ValueError("Cannot take average of an empty list")
    _check_numbers(*numbers)
    return sum(numbers) / len(numbers)
@safe_operation
def safe_percentage(part, whole):
    _check_numbers(part, whole)
    return part / whole * 100
if __name__ == "__main__":
    tests = [("safe_add(5, 'a')",                   safe_add(5, "a")),
             ("safe_subtract(10, 4)",               safe_subtract(10, 4)),
             ("safe_multiply(6, 7)",                safe_multiply(6, 7)),
             ("safe_divide(10, 0)",                 safe_divide(10, 0)),
             ("safe_floor_divide(17, 5)",           safe_floor_divide(17, 5)),
             ("safe_modulus(17, 5)",                safe_modulus(17, 5)),
             ("safe_power(0, -1)",                  safe_power(0, -1)),
             ("safe_sqrt(16)",                      safe_sqrt(16)),
             ("safe_log(-1)",                       safe_log(-1)),
             ("safe_factorial(5)",                  safe_factorial(5)),
             ("safe_average([10, 20, 30])",         safe_average([10, 20, 30])),
             ("safe_percentage(45, 60)",            safe_percentage(45, 60)),]
    for call, result in tests:
        print(f"{call:32} -> {result}")
