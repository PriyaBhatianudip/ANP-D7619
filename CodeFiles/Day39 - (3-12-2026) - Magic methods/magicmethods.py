class BankAccount:

    def __init__(self, accountno, name, balance):
        self.accountno = accountno
        self.name = name
        self.balance = balance

    def __str__(self):
        return f"Account No. : {self.accountno}\nName: {self.name}\nBalance: {self.balance}"

    def __add__(self, other):
        return self.balance + other.balance

    def __gt__(self, other):
        return self.balance > other.balance

    def __eq__(self, other):
        return self.balance == other.balance

    def __len__(self):
        return len(str(self.accountno))


acc1 = BankAccount("1101", "AA", 50000)
acc2 = BankAccount("1102", "BB", 80000)

print(acc1)

print("Combined Balance : ", acc1 + acc2)

print("Is the balance of AA is greater than BB : ", acc1>acc2)

print("Is the balance of AA is equal to BB : ", acc1==acc2)

print("Account Number Length : ", len(acc1))
