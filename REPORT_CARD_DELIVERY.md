# Report-card delivery

Sambilila Core supports three separate report-card delivery actions for authorized administrators and assigned grade teachers: email, WhatsApp, and SMS. A report card must be marked **published** before any channel can send it. If no published report card exists, the student sees a friendly message asking them to contact the grade teacher.

## Provider approach

| Channel | Implementation | Configuration |
|---|---|---|
| Email | Django SMTP with a full HTML report-card summary and plain-text fallback | `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL` |
| WhatsApp | Meta WhatsApp Cloud API text request | `WHATSAPP_API_URL`, `WHATSAPP_ACCESS_TOKEN` |
| SMS | Hosted HTTP gateway using Jasmin-compatible parameters | `SMS_GATEWAY_URL`, `SMS_GATEWAY_USERNAME`, `SMS_GATEWAY_PASSWORD`, `SMS_GATEWAY_FROM` |

Django's email framework supports SMTP and richer multipart messages through `EmailMultiAlternatives`. Meta requires WhatsApp recipients to opt in; service messages are available within a customer-service window, while approved templates are required outside that window. Jasmin's open-source HTTP API accepts `to`, `from`, `username`, `password`, and `content` fields, which is why the SMS adapter uses those standard parameters.

## PythonAnywhere `.env` values

Add only the values for the channels you want to activate. Keep this file private and do not commit it.

```env
# Email
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=reports@example.com
EMAIL_HOST_PASSWORD=replace-with-smtp-password-or-app-password
DEFAULT_FROM_EMAIL=reports@example.com

# WhatsApp Cloud API
WHATSAPP_API_URL=https://graph.facebook.com/v26.0/PHONE_NUMBER_ID/messages
WHATSAPP_ACCESS_TOKEN=replace-with-meta-access-token

# Hosted SMS gateway / Jasmin-compatible HTTP API
SMS_GATEWAY_URL=https://sms.example.com/send
SMS_GATEWAY_USERNAME=replace-with-gateway-username
SMS_GATEWAY_PASSWORD=replace-with-gateway-password
SMS_GATEWAY_FROM=Sambilila
```

The `WHATSAPP_API_URL` must contain the actual Meta business phone-number ID. WhatsApp phone numbers should include the international country code, such as `+260...`. The SMS gateway URL must be the HTTPS endpoint supplied by the chosen provider; `127.0.0.1:1401` is only appropriate when Jasmin is running on the same host, which is not the standard PythonAnywhere arrangement.

## Staff workflow

Open **Students**, choose a student, select **Open report card**, and use one channel at a time from the **Send to the guardian** panel. Administrators can send for any student. Teachers can send only for students whose class has that teacher assigned as `class_teacher`.

## Privacy and delivery behavior

Guardian email addresses and phone numbers remain encrypted through the existing student model properties. The application does not write message bodies, tokens, passwords, or full contact details to the audit log. Provider responses indicate acceptance or rejection; final WhatsApp delivery status requires the provider's delivery webhooks, which can be added later without changing the send buttons.

## References

- Django email documentation: https://docs.djangoproject.com/en/6.1/topics/email/
- Meta WhatsApp service-message documentation: https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/send-messages
- Jasmin HTTP API documentation: https://docs.jasminsms.com/en/latest/apis/http/index.html
