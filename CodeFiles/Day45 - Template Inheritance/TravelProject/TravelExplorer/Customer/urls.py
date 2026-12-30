from django.urls import path, reverse_lazy
from . import views
from django.contrib.auth import views as auth_views
urlpatterns = [
    path('',views.home, name='home'),
    path('destinations/', views.destinations, name='destinations'),
    path('packages/', views.packages, name='packages'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('loginsignup/', views.loginsignup, name='loginsignup'),
    path('login/', views.login, name='login'),
    path('logout/', views.customer_logout, name='customer_logout'),
    path('signup/', views.signup, name='signup'),
    path('register/', views.register_customer, name="register_customer"),
    path('password-reset/', auth_views.PasswordResetView.as_view
         (template_name='Customer/password_reset.html',
          email_template_name='Customer/password_reset_email.html',
          subject_template_name='Customer/password_reset_subject.txt',
          success_url=reverse_lazy('password_reset_done')
          ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view
         (template_name='Customer/password_reset_done.html'),
         name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='Customer/password_reset_confirm.html',
        success_url=reverse_lazy('password_reset_complete')
    ), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='Customer/password_reset_complete.html'
    ), name='password_reset_complete'),
    path('set-city/', views.set_city_cookie, name="set_city"),
    path('get-city/', views.get_city_cookie, name="get_city"),
    path('delete-city/', views.delete_city_cookie, name="delete_city"),
    
]