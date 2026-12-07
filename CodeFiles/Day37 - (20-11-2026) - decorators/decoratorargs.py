def mydecorator(func):
    def wrapper(*args, **kwargs):
        print("Before function execution")
        func(*args, **kwargs)
        print("After function execution")
    return wrapper

def secondecorator(func):
    def wrapper(*args, **kwargs):
        print("second decorator started")
        func(*args, **kwargs)
        print("second decorator finished")
    return wrapper

@mydecorator
@secondecorator
def welcome(name):
    print("Welcome " + name)

name1 = input("Enter your name: ")
welcome(name1)