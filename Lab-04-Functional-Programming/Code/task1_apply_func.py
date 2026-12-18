def apply_func(func, value):
    return func(value)

def square(x): return x ** 2
def cube(x): return x ** 3
def double(x): return x * 2

def increment(x): return x + 1
def square_root(x): return x ** 0.5
def to_pounds(x): return x ** 2.205
def is_even(x): return x % 2 == 0
def total(x): return sum(x)

print(apply_func(total, [144, 66]))
