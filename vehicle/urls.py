
from django.urls import path
from . import views

urlpatterns = [
    
    path("home/",views.home,name="home"),

 
    path('vehicle_list/',views.vehicle_list,name="vehicle_list"),
    path('customer_list/',views.customer_list,name="customer_list"),

    path('add_vehicle/',views.add_vehicle,name="add_vehicle"),
    path('edit_vehicle/<int:id>/',views.edit_vehicle,name="edit_vehicle"),
    path('delete_vehicle/<int:id>/',views.delete_vehicle,name="delete_vehicle"),
    path('register/',views.register,name="register"),
    path('login/',views.user_login,name="login"),
    path("logout/", views.logout, name="logout"),
    path("download-excel/", views.download_excel, name="download_excel"),
    path("forgot_password/", views.forgot_password, name="forgot_password"),
       
    path("reset_password/<str:token>/", views.reset_password, name="reset_password"),
    path("customer_dashbaord/",views.customer_dashboard,name="customer_dashboard"),
    path("admin_dashbaord/",views.admin_dashboard,name="admin_dashboard"),

    path("mechanic-list/", views.mechanic_list, name="mechanic_list"),
    path("rating/", views.rating, name="rating"),
    path("mechanic/<int:id>/reviews/", views.mechanic_reviews, name="mechanic_reviews"),
     path('customer_vehicles_list/', views.customer_vehicle_list, name='customer_vehicle_list'),
     path('customer_vehicles_add/', views.customer_vehicle_add, name='customer_vehicle_add'),
     path('customer_mechanic_list/', views.customer_mechanic_list, name='customer_mechanic_list'),
    path('customer_edit_vehicle/<int:id>/',views.customer_edit_vehicle,name="customer_edit_vehicle"),
    path('customer_delete_vehicle/<int:id>/',views.customer_delete_vehicle,name="customer_delete_vehicle"),




     path('delete_mechanic/<int:id>/', views.delete_mechanic, name='delete_mechanic'),




    # path("reset_password/", views.reset_password, name="reset_password"),







    
]