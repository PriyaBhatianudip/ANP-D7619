from django.db import models
from django.contrib.auth.models import User


# Create your models here.
class Customer(models.Model):
    
    user = models.OneToOneField(User, 
                                on_delete=models.CASCADE, null=True, blank=True)
    
    
    name= models.CharField(max_length=100)
    email= models.EmailField(unique=True)
    phone=models.CharField(max_length=15)
    city = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name