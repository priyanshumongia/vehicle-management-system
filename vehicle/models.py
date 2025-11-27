
from pickle import TRUE
# from bs4 import Comment
from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

from django.db import models
from django.contrib.auth.models import AbstractUser

 

class User(AbstractUser):
    USER_TYPES = (
        (1, 'is_superuser'),
        (2, 'Mechanic'),
        (3, 'Customer'),
    )

    user_type = models.IntegerField(choices=USER_TYPES )
    image = models.ImageField(upload_to='profile_images/', null=True, blank=True)
    phone = models.CharField(max_length=15, unique=True, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    gender = models.CharField(max_length=50, null=True, blank=True)




    

class Vehicle(models.Model):
    
    vehicle_owner= models.CharField(max_length=50)
    vehicle_name= models.CharField(max_length=50)
    manufacturer = models.CharField(max_length=50)

    model=models.CharField( max_length=50)
    registration_number = models.CharField(max_length=50, unique=True)
    color = models.CharField(max_length=50)

    image =  models.ImageField( upload_to='vehicle_images/')

    document = models.FileField(upload_to='vehicle_documents/')
    
    
    
    def __str__(self):
        return f"{self.vehicle_name} - {self.registration_number}"
    




class Rating(models.Model):
    mechanic = models.ForeignKey(User,on_delete=models.CASCADE,related_name="ratings")
    customer= models.ForeignKey(User, on_delete=models.CASCADE, related_name="given_rating")
    rating= models.IntegerField(default=1)
    Comment= models.TextField(blank=True,null=True)


    def __str__(self):
        return f"{self.mechanic.email} - {self.rating}"


        