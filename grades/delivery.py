import json
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

from .reporting import build_grade_rows, report_card_average


class DeliveryError(Exception):
    """A safe, user-facing delivery configuration or transport error."""


def recipient_details(student):
    guardian_name = (student.guardian_name or '').strip() or 'Parent or guardian'
    email = (student.guardian_email or '').strip()
    phone = (student.guardian_phone or '').strip()
    return guardian_name, email, phone


def build_report_context(report_card):
    rows = build_grade_rows(report_card)
    guardian_name, email, phone = recipient_details(report_card.student)
    return {
        'report_card': report_card,
        'student': report_card.student,
        'guardian_name': guardian_name,
        'guardian_email': email,
        'guardian_phone': phone,
        'grade_rows': rows,
        'average': report_card_average(report_card, rows),
    }


def _plain_report_message(context):
    report_card = context['report_card']
    student = context['student']
    lines = [
        'Sambilila Core · Student Report Card',
        '',
        f'Student: {student.user.get_full_name()}',
        f'Student ID: {student.student_id}',
        f'Class: {report_card.class_obj.get_full_name()}',
        f'Term: {report_card.get_term_display()}',
        f'Year: {report_card.year}',
        f'Average: {context["average"]:.2f}%' if context['average'] is not None else 'Average: Not available',
    ]
    if report_card.rank:
        lines.append(f'Class rank: {report_card.rank}')
    lines.extend(['', 'Subject results:'])
    if context['grade_rows']:
        for row in context['grade_rows']:
            average = f'{row["average"]:.1f}%' if row['average'] is not None else '—'
            lines.append(f'- {row["subject"]}: {average} ({row["letter"]})')
    else:
        lines.append('- No subject results were recorded.')
    if report_card.class_teacher_remarks:
        lines.extend(['', f"Class teacher's remarks: {report_card.class_teacher_remarks}"])
    if report_card.head_teacher_remarks:
        lines.extend(['', f"Head teacher's remarks: {report_card.head_teacher_remarks}"])
    lines.extend(['', 'Please contact the school if you have questions about this report card.'])
    return '\n'.join(lines)


def _require(value, message):
    if not value:
        raise DeliveryError(message)
    return value


def send_email_report_card(report_card):
    context = build_report_context(report_card)
    email = _require(context['guardian_email'], 'No guardian email address is recorded for this student.')
    subject = f'Sambilila Core report card · {context["student"].user.get_full_name()}'
    text_body = _plain_report_message(context)
    html_body = render_to_string('grades/report_card_email.html', context)
    message = EmailMultiAlternatives(
        subject=subject,
        body=text_body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[email],
    )
    message.attach_alternative(html_body, 'text/html')
    try:
        sent = message.send(fail_silently=False)
    except Exception as exc:
        raise DeliveryError(f'Email could not be sent: {exc}') from exc
    if sent != 1:
        raise DeliveryError('The email service did not accept the report card.')
    return email


def _http_request(url, data=None, headers=None, method='POST'):
    request = urllib.request.Request(
        url,
        data=data,
        headers=headers or {},
        method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=12) as response:
            body = response.read(200_000).decode('utf-8', errors='replace')
            return response.status, body
    except urllib.error.HTTPError as exc:
        body = exc.read(4_000).decode('utf-8', errors='replace')
        raise DeliveryError(f'Messaging service rejected the request ({exc.code}).') from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise DeliveryError('The messaging service could not be reached.') from exc


def send_whatsapp_report_card(report_card):
    context = build_report_context(report_card)
    phone = _require(context['guardian_phone'], 'No guardian phone number is recorded for this student.')
    endpoint = _require(getattr(settings, 'WHATSAPP_API_URL', ''), 'WhatsApp delivery is not configured.')
    token = _require(getattr(settings, 'WHATSAPP_ACCESS_TOKEN', ''), 'WhatsApp access token is not configured.')
    body = _plain_report_message(context)
    payload = {
        'messaging_product': 'whatsapp',
        'recipient_type': 'individual',
        'to': phone,
        'type': 'text',
        'text': {'preview_url': False, 'body': body},
    }
    status, response_body = _http_request(
        endpoint,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'},
    )
    if status < 200 or status >= 300:
        raise DeliveryError('WhatsApp did not accept the report card.')
    return phone


def send_sms_report_card(report_card):
    context = build_report_context(report_card)
    phone = _require(context['guardian_phone'], 'No guardian phone number is recorded for this student.')
    endpoint = _require(getattr(settings, 'SMS_GATEWAY_URL', ''), 'SMS delivery is not configured.')
    username = _require(getattr(settings, 'SMS_GATEWAY_USERNAME', ''), 'SMS gateway username is not configured.')
    password = _require(getattr(settings, 'SMS_GATEWAY_PASSWORD', ''), 'SMS gateway password is not configured.')
    message = _plain_report_message(context)
    params = {
        'username': username,
        'password': password,
        'to': phone,
        'content': message,
    }
    sender = getattr(settings, 'SMS_GATEWAY_FROM', '')
    if sender:
        params['from'] = sender
    status, response_body = _http_request(
        endpoint,
        data=urllib.parse.urlencode(params).encode('utf-8'),
        headers={'Content-Type': 'application/x-www-form-urlencoded'},
    )
    if status < 200 or status >= 300:
        raise DeliveryError('SMS gateway did not accept the report card.')
    return phone
