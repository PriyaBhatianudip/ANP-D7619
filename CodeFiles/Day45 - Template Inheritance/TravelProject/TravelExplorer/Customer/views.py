from django.shortcuts import render, redirect
from .forms import CustomerForm
from django.contrib.auth import login as auth_login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages




# Create your views here.
def home(request):
    return render(request, 'Customer/home.html')

def destinations(request):
    desination_list = [
        {
            'name':'Manali',
            'state':'Himachal Pradesh',
            'description':'Enjoy mountains, snowfall and adventure activities!!',
            'price':'12000'
        },
        {
            'name':'Goa',
            'state':'Goa',
            'description':'Explore beautiful beaches and exiciting nigthlife!!',
            'price':'15000'
        },
        {
            'name':'Jaipur',
            'state':'Rajesthan',
            'description':'Discover royal palaces and historical forts!!',
            'price':'10000'
        },
        {
            'name':'Munnar',
            'state':'Kerela',
            'description':'Experience beautiful tea gardens and greenery!!',
            'price':'18000'
        },
        {
            'name':'Udaipur',
            'state':'Rajesthan',
            'description':'Explore beautiful lakes and heritage hotels!!',
            'price':'14000'
        }
    ]
    
    return render(request, 'customer/destination.html', {'destinations':desination_list})


def packages(request):

    package_list = [

        {
            'name': 'Manali Adventure',
            'destination': 'Manali',
            'duration': '4 Days / 3 Nights',
            'price': 12000,
            'available': True,
            'offer': '10% discount'
        },

        {
            'name': 'Goa Holiday',
            'destination': 'Goa',
            'duration': '5 Days / 4 Nights',
            'price': 18000,
            'available': True,
            'offer': 'Free breakfast'
        },

        {
            'name': 'Rajasthan Heritage Tour',
            'destination': 'Jaipur',
            'duration': '6 Days / 5 Nights',
            'price': 25000,
            'available': False,
            'offer': ''
        },

        {
            'name': 'Munnar Nature Trip',
            'destination': 'Munnar',
            'duration': '3 Days / 2 Nights',
            'price': 8000,
            'available': True,
            'offer': '5% discount'
        }

    ]

    return render(request, 'Customer/packages.html', {
        'packages': package_list
    })
    
def about(request):
    return render(request, 'Customer/about.html')

def contact(request):

    if request.method == 'POST':

        customer_name = request.POST.get('customer_name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        print("Customer Name:", customer_name)
        print("Email:", email)
        print("Subject:", subject)
        print("Message:", message)

        return render(request, 'Customer/contact.html', {
            'success': True,
            'customer_name': customer_name
        })

    return render(request, 'Customer/contact.html')

def login(request):
    if request.method=="POST":
        form=AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user=form.get_user()
            auth_login(request,user)
            messages.success(request, "Login Successfull!!")
            return redirect('home')
    else:
        form=AuthenticationForm()
    return render(request, 'Customer/login.html',{'form':form})


def signup(request):
    return render(request, 'Customer/signup.html')

def loginsignup(request):
    return render(request, 'Customer/loginsignup.html')

def register_customer(request):
    if request.method=="POST":
        form = CustomerForm(request.POST)
        print("Form data received !!!")
        if form.is_valid():
            print("Form values are valid!!")
            form.save()
            print("Form data saved successfully!!")
            return redirect('home')
        else:
            print("Form Errors : ", form.errors)
    else:
            form=CustomerForm()
            print("Form sent to user successfully!!")
    return render(request, 'Customer/register.html', {'form':form})

def customer_login(request):
    if request.method== "POST":
        form= AuthenticationForm(request, data=request.POST)
    
        if form.is_valid():
            user =form.get_user()
            
            login(request,user)
            
            messages.success(request, f"Welcome back {user.username}!!")
            
            return redirect('home')
        else:
            print("Errors : ", form.errors)
        
    else:
        form=AuthenticationForm()
        return render(request, 'Customer/login.html', {'form':form})

def customer_logout(request):
    logout(request)
    
    messages.success(request, "You have logged out Successfully!!")
    return redirect('home')

# reading a cookie
def get_city_cookie(request):
    city = request.COOKIES.get('city')
    print("Getting cookie value : ", city)
    return render(request, 'Customer/cookie.html', {'city':city})

# to set a cookie
def set_city_cookie(request):
    response =  render(request, 'Customer/cookie.html')
    
    response.set_cookie('city', 'Delhi', max_age=3600)
    print("Cookie set with city value Delhi")
    return response

# to delete a cookie
def delete_city_cookie(request):
    response =  render(request, 'Customer/cookie.html')
    
    response.delete_cookie('city')
    print("Deleting cookie with key: city")
    return response