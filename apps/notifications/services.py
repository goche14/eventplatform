from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings


class EmailService:
    @staticmethod
    def send(subject: str, template_name: str, context: dict, recipient_list: list) -> None:
        html_content = render_to_string(template_name, context)
        text_content = html_content.replace("<br>", "\n").replace("</p>", "\n")
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=recipient_list,
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send(fail_silently=False)
