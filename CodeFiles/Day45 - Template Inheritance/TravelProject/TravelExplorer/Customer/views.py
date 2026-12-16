from django.shortcuts import render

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