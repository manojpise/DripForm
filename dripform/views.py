import logging
import smtplib
from datetime import datetime
from io import BytesIO

from dateutil.relativedelta import relativedelta
from django.conf import settings
from django.contrib import messages
from django.core.mail import EmailMessage
from django.shortcuts import render
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

from .forms import ContactForm

logger = logging.getLogger(__name__)

DOMAIN_DETAILS = {
    'digital_marketing': {
        'title': 'Digital Marketing Intern',
        'responsibilities': (
            'collaborating with the marketing team to devise innovative and data-driven social media strategies, '
            'overseeing the implementation of email marketing campaigns, and providing regular performance reports. '
            'You will also contribute to brainstorming creative content ideas for engagement across different platforms.'
        ),
    },
    'web_development': {
        'title': 'Web Development Intern',
        'responsibilities': (
            'working on the development and maintenance of user-friendly, visually appealing, and functional websites. '
            'You will focus on optimizing websites for speed and performance, implementing responsive designs, '
            'and collaborating with backend developers to ensure seamless integration of various systems.'
        ),
    },
    'data_analysis': {
        'title': 'Data Analysis Intern',
        'responsibilities': (
            'analyzing large and complex datasets to identify trends, patterns, and insights that can guide strategic decisions. '
            'Your work will involve preparing detailed reports, creating interactive dashboards, and presenting findings '
            'in a clear and compelling manner to stakeholders.'
        ),
    },
    'python_programming': {
        'title': 'Python Programming Intern',
        'responsibilities': (
            'writing clean, maintainable Python code for automation scripts, backend web services, and data processing pipelines. '
            'You will practice unit testing, API integration, and modular software design alongside mentors.'
        ),
    },
    'java_programming': {
        'title': 'Java Programming Intern',
        'responsibilities': (
            'building object-oriented backend services, REST APIs, and core application modules in enterprise Java. '
            'You will participate in code reviews, debugging, and clean architecture practices.'
        ),
    },
    'android_development': {
        'title': 'Android Developer Intern',
        'responsibilities': (
            'designing responsive mobile user interfaces, implementing modern Android app components, '
            'and testing application flows for performance and usability across devices.'
        ),
    },
    'cloud_computing': {
        'title': 'Cloud Computing Intern',
        'responsibilities': (
            'configuring reliable cloud environments, containerized workloads, and automated CI/CD deployment workflows '
            'while following security and observability best practices.'
        ),
    },
}


def index_view(request):
    """Renders the home page with index.html."""
    return render(request, 'index.html')


def _format_duration_label(months: int) -> str:
    return '1 month' if months == 1 else f'{months} months'


def _build_offer_email_body(
    name: str,
    selected_domain: dict,
    today: datetime,
    start_date_str: str,
    end_date_str: str,
    duration_months: int,
) -> str:
    duration_label = _format_duration_label(duration_months)
    return (
        f"Welcome to the dripForm Technologies Internship Program.\n\n"
        f"Date: {today.strftime('%d %B %Y')}\n\n"
        f"Congratulations, {name}!\n\n"
        f"Dear {name},\n\n"
        f"We are delighted to inform you that you have been selected for the {selected_domain['title']} position. "
        "We were highly impressed by your qualifications and enthusiasm to learn during the selection process, "
        "and we are excited to welcome you to our team.\n\n"
        f"Your internship will commence on {start_date_str} and will continue until {end_date_str} "
        f"({duration_label}).\n"
        "This is an unpaid internship.\n"
        "Your work will be conducted remotely.\n\n"
        f"During your internship, your responsibilities will include {selected_domain['responsibilities']}\n"
        "You will work under the supervision of dripForm Technologies, who will guide, mentor, "
        "and support you throughout your internship.\n\n"
        "Please note that this offer letter does not guarantee full-time employment with the company. "
        "However, based on your performance, you may receive a pre-placement offer.\n\n"
        "If you have any questions, feel free to contact us at dripformtechnologies@gmail.com.\n\n"
        "Sincerely,\n\n"
        "dripForm Technologies\n"
    )


def _build_offer_pdf(
    name: str,
    selected_domain: dict,
    today: datetime,
    start_date_str: str,
    end_date_str: str,
    duration_months: int,
) -> bytes:
    duration_label = _format_duration_label(duration_months)

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    page_width, _ = letter
    margin_x = inch
    max_text_width = page_width - (2 * margin_x)

    # Vector dripForm Technologies brand badge (replaces legacy third-party stock JPEGs)
    p.setFillColorRGB(0.08, 0.08, 0.08)
    p.roundRect(margin_x, 9.75 * inch, 0.52 * inch, 0.52 * inch, 8, fill=1, stroke=0)
    p.setFillColorRGB(0.89, 0.83, 0.49)
    p.circle(margin_x + 0.17 * inch, 9.98 * inch, 0.075 * inch, fill=1, stroke=0)
    p.setFillColorRGB(1, 1, 1)
    p.setFont('Helvetica-Bold', 16)
    p.drawString(margin_x + 0.28 * inch, 9.93 * inch, 'F')

    p.setFillColorRGB(0.08, 0.08, 0.08)
    p.setFont('Helvetica-Bold', 14)
    p.drawString(margin_x + 0.68 * inch, 10.05 * inch, 'dripForm Technologies')
    p.setFillColorRGB(0.36, 0.36, 0.34)
    p.setFont('Helvetica', 9)
    p.drawString(margin_x + 0.68 * inch, 9.86 * inch, 'Remote Internship Program')

    p.setFillColorRGB(0.08, 0.08, 0.08)
    p.setFont('Helvetica-Bold', 14)
    p.drawRightString(page_width - margin_x, 10.0 * inch, 'INTERNSHIP OFFER LETTER')

    p.setStrokeColorRGB(0.85, 0.85, 0.82)
    p.line(margin_x, 9.52 * inch, page_width - margin_x, 9.52 * inch)

    ref_prefix = (''.join(ch for ch in name if ch.isalnum())[:2] or 'DF').upper()
    paragraphs = [
        f"Date: {today.strftime('%d/%m/%Y')} | ID: DF{today.strftime('%y%m%d')}{ref_prefix}",
        f"Dear {name},",
        (
            f"We are excited to extend an offer for the position of {selected_domain['title']} at dripForm Technologies. "
            "This internship is designed to provide you with an enriching and transformative experience that will help you "
            "develop practical skills, build professional relationships, and advance your career aspirations."
        ),
        (
            f"The internship will begin on {start_date_str} and conclude on {end_date_str}, "
            f"spanning a duration of {duration_label}."
        ),
        'Key Responsibilities:',
        selected_domain['responsibilities'][0].upper() + selected_domain['responsibilities'][1:],
        (
            "Throughout your internship, you will work closely with experienced mentors and team members who will guide you in "
            "navigating the challenges and seizing the opportunities presented by your role. We aim to create an environment that "
            "fosters collaboration, innovation, and continuous learning."
        ),
        (
            "Please note that this is an unpaid internship, and your work will be conducted remotely. "
            "It is essential that you have a laptop available for your daily tasks during the internship period."
        ),
        (
            "This offer letter does not guarantee full-time employment with dripForm Technologies; however, exceptional "
            "performance during your internship may result in a pre-placement offer for a future role within our organization."
        ),
        "We are delighted to have you on board and are confident that you will make the most of this opportunity.",
        "Warm regards,\ndripForm Technologies",
    ]

    p.setFillColorRGB(0.08, 0.08, 0.08)
    p.setFont('Helvetica', 10)
    y_position = 9.1 * inch
    line_height = 14
    paragraph_gap = 8

    for paragraph in paragraphs:
        for sub_line in paragraph.split('\n'):
            wrapped_lines = simpleSplit(sub_line.strip(), 'Helvetica', 10, max_text_width) or ['']
            for line in wrapped_lines:
                if y_position < 1.55 * inch:
                    break
                p.drawString(margin_x, y_position, line)
                y_position -= line_height
        y_position -= paragraph_gap

    p.setStrokeColorRGB(0.85, 0.85, 0.82)
    p.line(margin_x, 1.35 * inch, page_width - margin_x, 1.35 * inch)

    p.setFillColorRGB(0.36, 0.36, 0.34)
    p.setFont('Helvetica', 9.5)
    p.drawString(margin_x, 1.05 * inch, 'dripForm Technologies - Shaping Future Leaders')
    p.drawRightString(page_width - margin_x, 1.05 * inch, 'dripformtechnologies@gmail.com')

    p.showPage()
    p.save()
    return buffer.getvalue()


def _next_cohort_window(today: datetime, duration_months: int) -> tuple[datetime, datetime]:
    start_date = (today + relativedelta(months=1)).replace(day=1)
    end_date = start_date + relativedelta(months=duration_months) - relativedelta(days=1)
    return start_date, end_date


def _smtp_credentials_missing() -> bool:
    return (
        settings.EMAIL_BACKEND == 'django.core.mail.backends.smtp.EmailBackend'
        and (not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD)
    )


def contact_view(request):
    """
    Handles the contact form submission, generates a personalized internship offer letter PDF,
    and emails it to the candidate with graceful error handling.
    """
    today = datetime.today()
    cohort_start_date, _ = _next_cohort_window(today, 1)
    cohort_start_str = cohort_start_date.strftime('%d %B %Y')

    def render_contact(bound_form: ContactForm, status: int = 200):
        return render(
            request,
            'contact.html',
            {'form': bound_form, 'cohort_start': cohort_start_str},
            status=status,
        )

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            domain = form.cleaned_data['domain']
            duration_months = int(form.cleaned_data['duration'])

            selected_domain = DOMAIN_DETAILS[domain]

            start_date, end_date = _next_cohort_window(today, duration_months)
            start_date_str = start_date.strftime('%d %B %Y')
            end_date_str = end_date.strftime('%d %B %Y')

            if _smtp_credentials_missing():
                logger.warning('SMTP email delivery skipped: EMAIL_HOST_USER or EMAIL_HOST_PASSWORD is not configured.')
                messages.error(
                    request,
                    'Email delivery is currently unavailable because the mail server is not configured. '
                    'Please contact dripformtechnologies@gmail.com for assistance.',
                )
                return render_contact(form, status=503)

            email_body = _build_offer_email_body(
                name, selected_domain, today, start_date_str, end_date_str, duration_months
            )
            pdf_bytes = _build_offer_pdf(
                name, selected_domain, today, start_date_str, end_date_str, duration_months
            )

            mail = EmailMessage(
                subject='Internship Offer Letter - dripForm Technologies',
                body=email_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[email],
            )
            mail.attach('InternshipOfferLetter.pdf', pdf_bytes, 'application/pdf')

            try:
                mail.send()
            except (smtplib.SMTPException, OSError):
                logger.exception('Failed to send internship offer letter email to %s', email)
                messages.error(
                    request,
                    'We could not send your internship offer letter right now due to a mail server error. '
                    'Please try again later or email dripformtechnologies@gmail.com.',
                )
                return render_contact(form, status=502)

            messages.success(
                request,
                f'Thank you, {name}! Your internship offer letter has been sent to {email}.',
            )
            return render_contact(ContactForm())
    else:
        requested_domain = request.GET.get('domain', '').strip()
        initial = {'domain': requested_domain} if requested_domain in DOMAIN_DETAILS else None
        form = ContactForm(initial=initial)

    return render_contact(form)
