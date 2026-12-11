
from django.shortcuts import render


def home(request):
    print("Request Object Values ")
    print("Request Method : ", request.method)
    print("Request Path : ", request.path)
    print("Request Body : ", request.body)
    print("Request Headers : ", request.headers)
    name="Travel Explorer"
    destination = "Shimla"
    # print("Request Meta : ", request.meta)
    # print("Request Cookies : ", request.cookies)
    # print("Request Cookies Values : ", request.cookies)

    return render(request, 'travel/home.html',
                  {'website_name':name, 'destination':destination})


def destinations(request):
    print("Request Object Values ")
    print("Request Method : ", request.method)
    print("Request Path : ", request.path)
    print("Request Body : ", request.body)
    print("Request Headers : ", request.headers)

    places =['Manali', 'Goa', 'Jaipur', 'Udaipur', 'Shimla']

    return render(request, 'travel/destinations.html', {'places':places})


def packages(request):
    package = {
        'name':'Manali Explorer',
        'price': 12000,
        'available':False
    }

    return render(request, 'travel/packages.html', {'package':package})


def about(request):
    return render(request, 'travel/about.html')


def contact(request):
   if request.method == "POST":
       name = request.POST.get('name')
       email = request.POST.get('email')
       phone = request.POST.get('phone')
       subject = request.POST.get('subject')
       message = request.POST.get('message')

       return render(request, 'travel/contact.html',
                     {
                         'name': name,
                         'email': email,
                         'phone': phone,
                         'subject': subject,
                         'message': message,
                         'submitted': True
                     })
   else:
       return render(request, 'travel/contact.html')

def search_destinations(request):
    destination=request.GET.get('destination')
    return render(request, 'travel/search.html', {'place' :destination})
