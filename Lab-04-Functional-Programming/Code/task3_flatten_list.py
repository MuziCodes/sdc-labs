def flatten_list(nested):
    if not nested:
        return []
    first = nested[0]
    rest = flatten_list(nested[1:])
    if isinstance(first, list):
        return flatten_list(first) + rest
    return [first] + rest

nested = [1, [2, [3, 4], 5]]
print(flatten_list(nested))
