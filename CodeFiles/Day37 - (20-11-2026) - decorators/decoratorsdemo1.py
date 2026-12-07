def greet_decorator(func):
    def wrapper():
        print("Message before greetings!!")
        func()
        print("Message after greetings!!")
        return wrapper
    return wrapper

@greet_decorator
def greet():
    print("Hello Students")
    print("Welcome to Python Programming Session!!")

@greet_decorator
def sayHello():
    print("Hello Everyone!!")


# greet()
sayHello()
