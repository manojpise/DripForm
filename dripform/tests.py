import importlib.util
import re
import smtplib
import unittest
from unittest.mock import patch
from urllib.parse import unquote

from django.contrib.staticfiles import finders
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse


class HomePageTests(TestCase):
    def test_home_page_renders_and_uses_valid_static_assets(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')

        self.assertIn('/static/style.css', html)
        self.assertIn('/static/script.js', html)
        self.assertIn('dripForm Technologies', html)
        self.assertNotIn('fierceleap', html.lower())

        # Ensure broken legacy relative paths and placeholder strings are gone
        self.assertNotIn('src="images/', html)
        self.assertNotIn('src="./images/', html)
        self.assertNotIn('Hamburger.svg', html)
        self.assertNotIn('StudySyn.svg', html)
        self.assertNotIn('avatar1.png', html)
        self.assertNotIn('https://www.google.com/url?', html)

        # Verify every /static/... asset referenced in HTML exists in staticfiles finders
        static_refs = set(re.findall(r'(?:href|src)="(/static/[^"]+)"', html))
        self.assertTrue(static_refs)
        for ref in static_refs:
            rel_path = unquote(ref.removeprefix('/static/').split('?', 1)[0])
            self.assertIsNotNone(
                finders.find(rel_path),
                f'Missing static asset referenced in index.html: {rel_path}',
            )

    def test_home_page_exposes_scrollspy_section_targets_and_metadata(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')
        self.assertIn('<meta name="description"', html)
        for section_id in ('home', 'internship', 'how-it-works', 'testimonials', 'newsletter'):
            self.assertIn(f'data-section="{section_id}"', html)
            self.assertIn(f'id="{section_id}"', html)


@unittest.skipUnless(
    importlib.util.find_spec('whitenoise') is not None,
    'whitenoise is not installed in this Python environment',
)
@override_settings(DEBUG=False)
class StaticServingTests(TestCase):
    def test_static_files_served_when_debug_false(self):
        for url in [
            '/static/style.css',
            '/static/script.js',
            '/static/images/fi2.jpg',
            '/static/images/fi3.jpg',
            '/static/images/Google%20logo.jpeg',
        ]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f'Failed to serve {url} with DEBUG=False')


class ContactViewTests(TestCase):
    def test_contact_page_get(self):
        response = self.client.get(reverse('contact'))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')
        self.assertIn('name="name"', html)
        self.assertIn('name="email"', html)
        self.assertIn('name="domain"', html)
        self.assertIn('name="duration"', html)
        self.assertIn('/static/style.css', html)
        self.assertIn('/static/script.js', html)
        self.assertIn('dripForm Technologies', html)
        self.assertNotIn('fierceleap', html.lower())

    def test_contact_page_preselects_valid_domain_query_param(self):
        response = self.client.get(reverse('contact') + '?domain=python_programming')
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')
        self.assertRegex(html, r'<option value="python_programming" selected')

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        DEFAULT_FROM_EMAIL='offers@dripform.test',
    )
    def test_contact_post_supports_newly_aligned_tracks(self):
        response = self.client.post(
            reverse('contact'),
            data={
                'name': 'Aarav Sharma',
                'email': 'aarav@example.com',
                'domain': 'cloud_computing',
                'duration': '2',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('Cloud Computing Intern', mail.outbox[0].body)

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        DEFAULT_FROM_EMAIL='offers@dripform.test',
    )
    def test_contact_post_sends_offer_letter_with_selected_duration(self):
        response = self.client.post(
            reverse('contact'),
            data={
                'name': 'Manoj Pise',
                'email': 'manojpisepatil@gmail.com',
                'domain': 'digital_marketing',
                'duration': '3',
            },
        )
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')
        self.assertIn('Your internship offer letter has been sent to manojpisepatil@gmail.com', html)

        self.assertEqual(len(mail.outbox), 1)
        sent = mail.outbox[0]
        self.assertEqual(sent.from_email, 'offers@dripform.test')
        self.assertEqual(sent.to, ['manojpisepatil@gmail.com'])
        self.assertIn('dripForm Technologies', sent.subject)
        self.assertIn('dripForm Technologies', sent.body)
        self.assertNotIn('fierceleap', sent.body.lower())
        self.assertIn('Digital Marketing Intern', sent.body)
        self.assertIn('3 months', sent.body)

        self.assertEqual(len(sent.attachments), 1)
        filename, content, mimetype = sent.attachments[0]
        self.assertEqual(filename, 'InternshipOfferLetter.pdf')
        self.assertEqual(mimetype, 'application/pdf')
        self.assertTrue(content.startswith(b'%PDF-'))

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.smtp.EmailBackend',
        EMAIL_HOST_USER='sender@example.com',
        EMAIL_HOST_PASSWORD='secret',
        DEFAULT_FROM_EMAIL='sender@example.com',
    )
    def test_contact_post_handles_smtp_disconnected_gracefully(self):
        with patch(
            'dripform.views.EmailMessage.send',
            side_effect=smtplib.SMTPServerDisconnected('Connection unexpectedly closed'),
        ):
            response = self.client.post(
                reverse('contact'),
                data={
                    'name': 'Manoj Pise',
                    'email': 'manojpisepatil@gmail.com',
                    'domain': 'web_development',
                    'duration': '2',
                },
            )

        self.assertEqual(response.status_code, 502)
        html = response.content.decode('utf-8')
        self.assertIn('alert-error', html)
        self.assertIn('mail server error', html)
        self.assertIn('Manoj Pise', html)
        self.assertNotIn('secret', html)

    @override_settings(
        EMAIL_BACKEND='django.core.mail.backends.smtp.EmailBackend',
        EMAIL_HOST_USER='',
        EMAIL_HOST_PASSWORD='',
    )
    def test_contact_post_handles_missing_smtp_credentials_gracefully(self):
        response = self.client.post(
            reverse('contact'),
            data={
                'name': 'Manoj Pise',
                'email': 'manojpisepatil@gmail.com',
                'domain': 'data_analysis',
                'duration': '1',
            },
        )
        self.assertEqual(response.status_code, 503)
        html = response.content.decode('utf-8')
        self.assertIn('mail server is not configured', html)

    def test_contact_post_invalid_data(self):
        response = self.client.post(
            reverse('contact'),
            data={
                'name': ' ',
                'email': 'not-an-email',
                'domain': 'digital_marketing',
                'duration': '1',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)
        html = response.content.decode('utf-8')
        self.assertIn('field-errors', html)


class WsgiEntrypointTests(TestCase):
    def test_vercel_wsgi_app_importable(self):
        from api.wsgi import app

        self.assertIsNotNone(app)
