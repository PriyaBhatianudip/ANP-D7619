from django import forms
from .models import Customer
from django.contrib.auth.models import User


class CustomerForm(forms.ModelForm):
    username = forms.CharField(max_length=100)
    
    password = forms.CharField(widget=forms.PasswordInput, label="Password")
    
    confirmpassword = forms.CharField(widget=forms.PasswordInput, label="Confirm Password")
    
    CITY_CHOICES=[
        ('', 'Select City'),
        ('Delhi', 'Delhi'),
        ('Gurgaon', 'Gurgaon'),
        ('Noida', 'Noida'),
        ('Mumbai', 'Mumbai'),
        ('Pune', 'Pune'),
        ('Bangalore', 'Bangalore'),
        ('Hyderabad', 'Hyderabad'),
        ('Chennai', 'Chennai'),
        ('Kolkata', 'Kolkata'),
        ('Jaipur', 'Jaipur'),
        ('Agra', 'Agra'),
        ('Manali', 'Manali'),
        ('Shimla', 'Shimla'),
        ('Goa', 'Goa')
        ]
    
    city = forms.ChoiceField(choices=CITY_CHOICES, 
                             widget=forms.Select(attrs={'class':'form-select'}))
    
    class Meta:
        model = Customer
        fields = ['name', 'email','phone', 'city']
    
    def clean_username(self):
        username=self.cleaned_data['username']
        
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username already exists!!")

        return username
    
    def clean(self):
        cleaned_data = super().clean()
        
        password = cleaned_data.get('passsword')
        confirmpassword = cleaned_data.get('confirmpassword')
        
        if password and confirmpassword and password != self.confirmpassword:
            raise forms.ValidationError("Passwords do not match!!")
        
        return cleaned_data
    
    def save(self, commit=True):
        customer = super().save(commit=False)
        
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email = self.cleaned_data['email'],
            password=self.cleaned_data['password']
        )
        
        customer.user =user
        
        if commit:
            customer.save()
        return customer