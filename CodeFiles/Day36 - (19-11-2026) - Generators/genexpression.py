# generator to print first 10 even numbers

even_numbers = (x for x in range(1,21) if x % 2 == 0)

print(next(even_numbers))

print(next(even_numbers))
