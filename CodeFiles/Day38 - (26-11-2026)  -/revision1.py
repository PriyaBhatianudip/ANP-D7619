# import time
# # Q2. Create a generator function named countdown(n) that generates numbers from n down to 1.
# # when a counter shows a number, it must overwrite the previous number.
#
# def countdown(n):
#     while n>=1:
#         yield n
#         n-=1
#
# n = int(input("Enter a number:"))
# for i in countdown(n):
#     print(f"\r{i}", end="",flush=True)
#     time.sleep(0.5)
#

def print_values(func):
  def wrapper(*args,**kwargs):
   print("Generating Square Numbers...")
   result = func(*args,**kwargs)
   return result
  return wrapper

@print_values
def print_Squares(n):
  for i in range(1,n+1):
   yield i**2

# obj1 = print_Squares()
for square in print_Squares(6):
  print(square)


# print_values(print_values)