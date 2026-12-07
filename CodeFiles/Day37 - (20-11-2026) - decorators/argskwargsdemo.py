def addition(*args):
    sum = 0

    for n in args:
        sum+=n

    print("Sum : ",sum)

def displayStudents(**kwargs):
    print(kwargs)

addition(33,55)
addition(33,44,25)
addition(77)
addition(99,22,34,56,33,67)
addition()

displayStudents(name ="Rahul Gupta", age=23, fees = 32000, course="Python")