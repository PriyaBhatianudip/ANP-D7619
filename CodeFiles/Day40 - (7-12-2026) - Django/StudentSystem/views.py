from django.http import HttpResponse

def home(request):
	return HttpResponse("Welcome to Django First Project")


from django.shortcuts import render

# Create your views here.
