from django.shortcuts import get_object_or_404, render, redirect
from .models import Vehicle,User, Rating
from django.contrib import messages
from django.contrib.auth.hashers import make_password,check_password
from django.db.models import Q
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.drawing.image import Image
from django.conf import settings
import os
from .email_service import send_welcome_email
from django.utils.crypto import get_random_string
from django.core.mail import send_mail
from django.db.models import Avg
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
import re

 
 


# Create your views here.

@login_required(login_url='login')
def customer_edit_vehicle(request, id):
    vehicle = get_object_or_404(Vehicle, id=id)
    errors = {}

    if request.method == "POST":

       
        vehicle_owner = request.POST.get("vehicle_owner", "").strip()
        vehicle_name = request.POST.get("vehicle_name", "").strip()
        manufacturer = request.POST.get("manufacturer", "").strip()
        registration_number = request.POST.get("registration_number", "").strip()
        model = request.POST.get("model", "").strip()
        color = request.POST.get("color", "").strip()

        
        if not vehicle_owner:
            errors["vehicle_owner"] = "Vehicle owner cannot be blank."

        if not vehicle_name:
            errors["vehicle_name"] = "Vehicle name cannot be blank."

        if not manufacturer:
            errors["manufacturer"] = "Manufacturer cannot be blank."

        if not registration_number:
            errors["registration_number"] = "Registration number cannot be blank."

        if not model:
            errors["model"] = "Model cannot be blank."

        if not color:
            errors["color"] = "Color cannot be blank."

       
        if registration_number and Vehicle.objects.filter(registration_number=registration_number).exclude(id=id).exists():
            errors["registration_number"] = "Registration number already exists."
       

       
        if errors:
            return render(request, "customer_edit_vehicle.html", {
                "vehicle": vehicle,
                "errors": errors
            })

       
        vehicle.vehicle_owner = vehicle_owner
        vehicle.vehicle_name = vehicle_name
        vehicle.manufacturer = manufacturer
        vehicle.registration_number = registration_number
        vehicle.model = model
        vehicle.color = color

        if request.FILES.get("image"):
            vehicle.image = request.FILES["image"]

        if request.FILES.get("document"):
            vehicle.document = request.FILES["document"]

        vehicle.save()
        return redirect("customer_vehicle_list")

    return render(request, "customer_edit_vehicle.html", {"vehicle": vehicle})





@login_required(login_url='login')
def customer_mechanic_list(request):
    mechanics = User.objects.filter(user_type=2).annotate(
        avg_rating=Avg('ratings__rating')
    )

    query = request.GET.get("search")
    errors = {}

    if query is not None:
        trimmed = query.strip()

        if trimmed == "" and query != "":
            errors["query"] = "Do not enter only blank spaces."
            query = ""
        elif trimmed != "":
            mechanics = mechanics.filter(
                Q(first_name__icontains=trimmed) |
                Q(last_name__icontains=trimmed) |
                Q(email__icontains=trimmed)
            )


    sort_by = request.GET.get("sort")

    if sort_by == "latest":
        mechanics = mechanics.order_by("-id")
    elif sort_by == "oldest":
        mechanics = mechanics.order_by("id")
    elif sort_by == "rating_high":
        mechanics = mechanics.order_by("-avg_rating")
    elif sort_by == "rating_low":
        mechanics = mechanics.order_by("avg_rating")

    return render(request, "customer_mechanic_list.html", {
        "mechanics": mechanics,
        "search_query": query or "",
        "sort_by": sort_by or "",
        "errors": errors,
    })


@login_required(login_url='login')
def customer_vehicle_add(request):
    if request.method == "POST":
        vehicle_owner = request.POST.get("vehicle_owner")
        manufacturer = request.POST.get("manufacturer")
        vehicle_name = request.POST.get("vehicle_name")
        model = request.POST.get("model")
        registration_number = request.POST.get("registration_number")
        color = request.POST.get("color")

        image = request.FILES.get("image")
        document = request.FILES.get("document")

        errors = {}

        if not vehicle_owner:
            errors['vehicle_owner'] = "vehicle Owner is required."

        if not vehicle_name:
            errors['vehicle_name'] = "vehicle name is required."

        if not manufacturer:
            errors['manufacturer'] = "Manufacturer name is required."

        if not model:
            errors['model'] = "model is required."

        if not registration_number:
            errors['registration_number'] = "registration number is required."
        else:
            
            if Vehicle.objects.filter(registration_number=registration_number).exists():
                errors['registration_number'] = "Registration number already exists."

        if not color:
            errors['color'] = "color is required."

        if not image:
            errors['image'] = "vehicle image is required."

        if not document:
            errors['document'] = "vehicle document is required."

        if errors:
            return render(request, "customer_vehicle_add.html", {
                "errors": errors,
                "vehicle_owner": vehicle_owner,
                "vehicle_name": vehicle_name,
                "manufacturer": manufacturer,
                "model": model,
                "registration_number": registration_number,
                "color": color,
                "image": image,
                "document": document
            })

        Vehicle.objects.create(
            vehicle_owner=vehicle_owner,
            vehicle_name=vehicle_name,
            manufacturer=manufacturer,
            model=model,
            registration_number=registration_number,
            color=color,
            image=image,
            document=document
        )

        return redirect("customer_vehicle_list")

    return render(request, "customer_vehicle_add.html")




@login_required(login_url='login')
def delete_mechanic(request, id):

    mechanic = get_object_or_404(User, id=id, user_type=2)
    mechanic.delete()
    return redirect('mechanic_list')


def home(request):
    user_type = int(request.session.get("user_type", 0))  

    if user_type == 1:
        return redirect("admin_dashboard")

    elif user_type == 2:
        return redirect("mechanic_dashboard")

    elif user_type == 3:
        return redirect("customer_dashboard")

    return redirect("login")






@login_required(login_url='login')
def vehicle_list(request):


    vehicles = Vehicle.objects.all()
    query = request.GET.get('search')
    errors={}

     
    if query is not None:  
        trimmed = query.strip()

        if trimmed == "" and query != "":
             
            errors["query"]="do not blank space "
            query = ""    
        elif trimmed != "":
            
            vehicles = vehicles.filter(
                Q(vehicle_name__icontains=trimmed) |
                Q(vehicle_owner__icontains=trimmed) |
                Q(registration_number__icontains=trimmed)
            )
     
    sort_by = request.GET.get('sort')
    if sort_by == 'latest':
        vehicles = vehicles.order_by('-id')
    elif sort_by == 'oldest':
        vehicles = vehicles.order_by('id')

    context = {'errors':errors,
        'vehicles': vehicles,
        'search_query': query or "",
        'sort_by': sort_by or "",
    }
    return render(request, 'vehicle_list.html', context)



def customer_list(request):
    customers = User.objects.filter(user_type=3)
    query = request.GET.get('search')
    errors = {}

    
    if query is not None:
        trimmed = query.strip()

        
        if trimmed == "" and query != "":
            errors["query"] = "Do not enter only blank spaces."
            query = ""

        
        elif trimmed != "":
            customers = customers.filter(
                Q(first_name__icontains=trimmed) |
                Q(last_name__icontains=trimmed) |
                Q(email__icontains=trimmed)
            )

    
    sort_by = request.GET.get('sort')

    if sort_by == "latest":
        customers = customers.order_by("-id")
    elif sort_by == "oldest":
        customers = customers.order_by("id")

   
    context = {
        "customers": customers,
        "errors": errors,
        "search_query": query or "",
        "sort_by": sort_by or "",
    }

    return render(request, "customer_list.html", context)




@login_required(login_url='login')
def customer_vehicle_list(request):
    logged_in_name = request.user.first_name

    vehicles = Vehicle.objects.filter(
        vehicle_owner__iexact=logged_in_name
    )

    search = request.GET.get("search", "")
    sort = request.GET.get("sort", "")

    if search:
        vehicles = vehicles.filter(
            Q(vehicle_name__icontains=search) |
            Q(manufacturer__icontains=search) |
            Q(model__icontains=search) |
            Q(registration_number__icontains=search)
        )

    if sort == "latest":
        vehicles = vehicles.order_by("-id")
    elif sort == "oldest":
        vehicles = vehicles.order_by("id")

    return render(request, "customer_vehicle_list.html", {"vehicles": vehicles})







 

@login_required(login_url='login')
def add_vehicle(request):
    

    if request.method == "POST":
        vehicle_owner = request.POST.get("vehicle_owner")
        manufacturer = request.POST.get("manufacturer")
        vehicle_name = request.POST.get("vehicle_name")
        model = request.POST.get("model")
        registration_number = request.POST.get("registration_number")
        color = request.POST.get("color")

        image = request.FILES.get("image")
        document = request.FILES.get("document")

        errors = {}

        if not vehicle_owner:
            errors['vehicle_owner'] = "vehicle Owner is required."

        if not vehicle_name:
            errors['vehicle_name'] = "vehicle name is required."

        if not manufacturer:
            errors['manufacturer'] = "Manufacturer name is required."

        if not model:
            errors['model'] = "model is required."

        if not registration_number:
            errors['registration_number'] = "registration number is required."
        else:
            
            if Vehicle.objects.filter(registration_number=registration_number).exists():
                errors['registration_number'] = "Registration number already exists."

        if not color:
            errors['color'] = "color is required."

        if not image:
            errors['image'] = "vehicle image is required."

        if not document:
            errors['document'] = "vehicle document is required."

        if errors:
            return render(request, "add_vehicle.html", {
                "errors": errors,
                "vehicle_owner": vehicle_owner,
                "vehicle_name": vehicle_name,
                "manufacturer": manufacturer,
                "model": model,
                "registration_number": registration_number,
                "color": color,
                "image": image,
                "document": document
            })

        Vehicle.objects.create(
            vehicle_owner=vehicle_owner,
            vehicle_name=vehicle_name,
            manufacturer=manufacturer,
            model=model,
            registration_number=registration_number,
            color=color,
            image=image,
            document=document
        )

        return redirect("vehicle_list")

    return render(request, "add_vehicle.html")



        


   



@login_required(login_url='login')
def edit_vehicle(request, id):
    

    vehicle = get_object_or_404(Vehicle, id=id)
    errors = {}

    if request.method == "POST":

       
        vehicle_owner = request.POST.get("vehicle_owner", "").strip()
        vehicle_name = request.POST.get("vehicle_name", "").strip()
        manufacturer = request.POST.get("manufacturer", "").strip()
        registration_number = request.POST.get("registration_number", "").strip()
        model = request.POST.get("model", "").strip()
        color = request.POST.get("color", "").strip()

        
        if not vehicle_owner:
            errors["vehicle_owner"] = "Vehicle owner cannot be blank."

        if not vehicle_name:
            errors["vehicle_name"] = "Vehicle name cannot be blank."

        if not manufacturer:
            errors["manufacturer"] = "Manufacturer cannot be blank."

        if not registration_number:
            errors["registration_number"] = "Registration number cannot be blank."

        if not model:
            errors["model"] = "Model cannot be blank."

        if not color:
            errors["color"] = "Color cannot be blank."

       
        if registration_number and Vehicle.objects.filter(registration_number=registration_number).exclude(id=id).exists():
            errors["registration_number"] = "Registration number already exists."
       

       
        if errors:
            return render(request, "edit_vehicle.html", {
                "vehicle": vehicle,
                "errors": errors
            })

       
        vehicle.vehicle_owner = vehicle_owner
        vehicle.vehicle_name = vehicle_name
        vehicle.manufacturer = manufacturer
        vehicle.registration_number = registration_number
        vehicle.model = model
        vehicle.color = color

        if request.FILES.get("image"):
            vehicle.image = request.FILES["image"]

        if request.FILES.get("document"):
            vehicle.document = request.FILES["document"]

        vehicle.save()
        return redirect("vehicle_list")

    return render(request, "edit_vehicle.html", {"vehicle": vehicle})





@login_required(login_url='login')
def delete_vehicle(request,id):
    
    vehicle= get_object_or_404(Vehicle,id=id)
    vehicle.delete()

    return redirect("vehicle_list")  


@login_required(login_url='login')
def customer_delete_vehicle(request,id):
    
    vehicle= get_object_or_404(Vehicle,id=id)
    vehicle.delete()

    return redirect("customer_vehicle_list") 





def register(request):
    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        phone= request.POST.get("phone","").strip()
        password = request.POST.get("password", "").strip()
        confirm_password = request.POST.get("confirm_password", "").strip()
        user_type = request.POST.get("user_type", "").strip()

        errors = {}

        
        if not username:
            errors['username'] = "Username is required."
        elif User.objects.filter(username=username).exists():
            errors['username'] = "Username already exists."

       
        if not first_name:
            errors['first_name'] = "First name is required."

        if not last_name:
            errors['last_name'] = "Last name is required."

        


        if not phone:
            errors['phone']="phone number is required "    

         
        if not password:
            errors['password'] = "Password is required."

        if not confirm_password:
            errors['confirm_password'] = "Please confirm your password."

        elif password != confirm_password:
            errors['confirm_password'] = "Passwords do not match."

         
        if user_type not in ["1", "2", "3"]:
            errors['user_type'] = "Select a valid role (SuperUser / Mechanic / Customer)."

      
        if not email:
            errors["email"] = "Email is required"

        elif not re.match(r"^[a-zA-Z0-9._%+-]+@(gmail\.com|yahoo\.com|icloud\.com)$", email):
             errors["email"] = "Email must end with @gmail.com, @yahoo.com, or @icloud.com"

        elif User.objects.filter(email=email).exists():
            errors["email"] = "Email already exists"

        
        if errors:
            return render(request, "register.html", {
                "errors": errors,
                "username": username,
                "first_name": first_name,
                "last_name": last_name,
                "email": email,
                "phone":phone,
                "user_type": user_type
            })

        
        user = User.objects.create(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            password=make_password(password),
            user_type=int(user_type)    
        )

        print(user.email, "printemail")  

        send_welcome_email(user.email, user.username)

        messages.success(request, "Registration successful! You can now login.")
        return redirect("login")

    return render(request, "register.html")






def user_login(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "").strip()

        user = User.objects.filter(email=email).first()

        if not user:
            return render(request, "login.html", {"errors": {"email": "No user found."}})

        if not check_password(password, user.password):
            return render(request, "login.html", {"errors": {"password": "Incorrect password."}})

        
        login(request, user)

        
        request.session["user_type"] = user.user_type

        # Role redirect
        if user.user_type == 1:
            return redirect("admin_dashboard")
        elif user.user_type == 2:
            return redirect("mechanic_dashboard")
        elif user.user_type == 3:
            return redirect("customer_dashboard")

        return redirect("home")

    return render(request, "login.html")



def customer_dashboard(request):
    if request.session.get("user_type") != 3:
        messages.error(request, "Unauthorized: Customer access only.")
        return redirect("login")
    
    
    

    return render(request,"customer_dashboard.html")
 
  

def admin_dashboard(request):
    if request.session.get("user_type") != 1:
        messages.error(request, "Unauthorized: Admin access only.")
        return redirect("login")

    

    return render(request,"admin_dashboard.html")





@login_required(login_url='login')
def mechanic_list(request):
    

    mechanics = User.objects.filter(user_type=2).annotate(
        avg_rating=Avg('ratings__rating')
    )

    query = request.GET.get('search')
    errors = {}


    if query is not None:
        trimmed = query.strip()

 
        if trimmed == "" and query != "":
            errors["query"] = "Do not enter only blank spaces."
            query = ""


        elif trimmed != "":
            mechanics = mechanics.filter(
                Q(first_name__icontains=trimmed) |
                Q(last_name__icontains=trimmed) |
                Q(email__icontains=trimmed)
            )

    sort_by = request.GET.get('sort')

    if sort_by == 'latest':
        mechanics = mechanics.order_by('-id')
    elif sort_by == 'oldest':
        mechanics = mechanics.order_by('id')


    context = {
        "mechanics": mechanics,
        "errors": errors,
        "search_query": query or "",
        "sort_by": sort_by or "",
    }

    return render(request, "mechanic_table.html", context)

 


def logout(request):
    request.session.flush()  
    return redirect("login")




@login_required(login_url='login')
def download_excel(request):
    vehicles = Vehicle.objects.all()

    wb = Workbook()
    ws = wb.active
    ws.title = "Vehicles"

     
    ws.append(["ID", "Owner", "Name", "Manufacturer", "Model", "Registration", "Color", "Image"])

    
    ws.column_dimensions['H'].width = 18  

    for v in vehicles:
        ws.append([
            v.id, v.vehicle_owner, v.vehicle_name, v.manufacturer,
            v.model, v.registration_number, v.color, ""
        ])

        row_num = ws.max_row

        
        ws.row_dimensions[row_num].height = 60   

        if v.image:
            img_path = os.path.join(settings.MEDIA_ROOT, str(v.image))
            if os.path.exists(img_path):
                img = Image(img_path)
                img.width = 80
                img.height = 80
                ws.add_image(img, f"H{row_num}")

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="vehicles.xlsx"'

    wb.save(response)
    return response

 


def forgot_password(request):
    if request.method =="POST":
        # username = request.POST.get("username", "").strip()
        email=request.POST.get("email").strip()
        if not email :
            messages.error(request,"please enter ur email.")
            return render (request,"forgot_password.html")
        
        user = User.objects.filter(email=email).first()

        if not user :
            messages.error(request,"No user find with this email...  ")
            return render(request,"forgot_password.html")
        


        reset_token = get_random_string(length=32)
        user.reset_token = reset_token 
        user.save()

        reset_link = f"http://127.0.0.1:8000/reset_password/{reset_token}/"



        send_mail(
            "reset your password",
            f"Click the link to reset your password: {reset_link}",
            "pratish@codenomad.net",
            [user.email],  
            fail_silently=False

        )
        messages.success(request, "Password reset link sent to your email.")
        return redirect("login")

    return render(request, "forgot_password.html")


    

def reset_password(request, token):
     
    user = User.objects.filter(reset_token=token).first()

    
    if not user:
        messages.error(request, "Invalid or expired reset token.")
        return redirect("forgot_password")

    if request.method == "POST":
        password = request.POST.get("password", "").strip()
        confirm_password = request.POST.get("confirm_password", "").strip()

        if not password or not confirm_password:
            messages.error(request, "Please enter all fields.")
            return render(request, "reset_password.html", {"token": token})

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "reset_password.html", {"token": token})

         
        user.password = make_password(password)
        user.reset_token = ""   
        user.save()

        messages.success(request, "Password successfully updated! You can now login.")
        return redirect("login")

    return render(request, "reset_password.html", {"token": token})
    



@login_required(login_url='login')
def rating(request):

   
    # if not request.user.is_authenticated:
    #     return redirect("login")

  
    user_type = int(request.user.user_type)

    if user_type != 3:  
        messages.error(request, "Only customers can rate mechanics.")
        return redirect("mechanic_list")

    if request.method == "POST":
        mechanic_email = request.POST.get("mechanic_email")
        rating_value = int(request.POST.get("rating"))
        comment = request.POST.get("comment", "")

        mechanic = User.objects.filter(email=mechanic_email, user_type=2).first()
        if not mechanic:
            messages.error(request, "Mechanic not found.")
            return redirect("customer_mechanic_list")

        Rating.objects.create(
            mechanic=mechanic,
            customer=request.user,  
            rating=rating_value,
            Comment=comment
        )

        messages.success(request, "Rating submitted!")
        return redirect("customer_mechanic_list")

    return redirect("customer_mechanic_list")





@login_required(login_url='login')
def mechanic_reviews(request, id):
    mechanic = User.objects.filter(id=id, user_type=2).first()

    if not mechanic:
        messages.error(request, "Mechanic not found.")
        return redirect("mechanic_list")

    reviews = mechanic.ratings.all() 

    return render(request, "mechanic_reviews.html", {
        "mechanic": mechanic,
        "reviews": reviews
    })
