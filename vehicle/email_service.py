from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings

def send_welcome_email(to_email, username):
    subject = "Welcome to Our Website"
    from_email = settings.EMAIL_HOST_USER

    html_content = render_to_string("welcome_email.html", {
        "username": username,
    })

    msg = EmailMultiAlternatives(subject, "", from_email, [to_email])
    msg.attach_alternative(html_content, "text/html")
    msg.send()
