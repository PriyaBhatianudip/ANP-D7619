class Student:
    collegename = "ABC College"

    def __init__(self,name,marks):
        self.name = name
        self.marks = marks

    @classmethod
    def changeCollege(cls,collegename):
        cls.collegename = collegename

    def display(self):
        print(f"Students Name : {self.name}")
        print(f"Marks : {self.marks}")
        print(f"College Name : {self.collegename}")



s1 = Student("Lalit Sharma", 89)
s2 = Student("Aakash", 92)

s1.display()
s2.display()

Student.changeCollege("XYZ College")
s1.display()
s2.display()