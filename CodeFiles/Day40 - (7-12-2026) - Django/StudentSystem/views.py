from django.http import HttpResponse
from django.shortcuts import render

def home(request):
	return render(request, "StudentSystem/home.html")

def about(request):
	return HttpResponse("This is Django About Page")

def students(request):
	return HttpResponse("Welcome to Student Page")
from django.shortcuts import render

# Create your views here.
