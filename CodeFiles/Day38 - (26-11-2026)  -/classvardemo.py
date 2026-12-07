class Employee:
    companyname = "TATA Enterprises"
    employeecount =0

    def __init__(self,name,department,salary):
        self.name = name
        self.department = department
        self.salary = salary

        Employee.employeecount += 1

    def display(self):
        print(f"Employee Name: {self.name}")
        print(f"Employee Salary: {self.salary}")
        print(f"Employee Company: {self.companyname}")
        print(f"Employee Department: {self.department}")


e1 = Employee("AA", "IT", 55999)
e2 = Employee("BB", "Sales", 45000)
e3 = Employee("CC", "Accounts", 75000)

print("----------------------------")
e1.display()
print("----------------------------")
e2.display()
print("----------------------------")
e3.display()
print("----------------------------")
print(f"Total Employee Count: {Employee.employeecount}")