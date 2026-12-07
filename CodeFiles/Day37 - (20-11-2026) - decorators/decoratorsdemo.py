def greet():
    print("Hello Students")
    print("Welcome to Python Programming Session!!")

def greet_decorator(greet):
    def wrapper():
        print("Message before greetings!!")
        greet()
        print("Message after greetings!!")
        return wrapper
    return wrapper
ob = greet_decorator(greet)
ob()