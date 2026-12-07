def student_decorator(func):
    def wrapper(*args, **kwargs):
        print("Processing Student details...")
        result = func(*args, **kwargs)
        print("Student details processed successfully!!")
        return result
    return wrapper

@student_decorator
def displayStudents(**kwargs):
    name = kwargs.get("name")
    age = kwargs.get("age")
    course = kwargs.get("course")
    fees= kwargs.get("fees")

    return {"Name" :name,"Age":age,"Course":course,"Fees":fees}

nm = input("Enter your name:")
age=int(input("Enter your age:"))
course=input("Enter your course:")
fees=int(input("Enter your fees:"))

print("Student Information")
result = displayStudents(
    name=nm, age=age, course=course, fees=fees)

for key, value in result.items():
    print(f"{key} : {value}")