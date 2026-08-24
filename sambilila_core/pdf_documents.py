from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, PageBreak, SimpleDocTemplate, Spacer, Table, TableStyle

from grades.reporting import build_grade_rows, report_card_average


PLUM = colors.HexColor('#211329')
PLUM_LIGHT = colors.HexColor('#63307c')
COPPER = colors.HexColor('#dc6b3f')
MAIZE = colors.HexColor('#f5c84c')
MUTED = colors.HexColor('#736a78')
LINE = colors.HexColor('#e7dfe3')
SOFT = colors.HexColor('#f3eef0')


def _styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle('CoreTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=20, leading=24, textColor=PLUM, alignment=TA_CENTER, spaceAfter=5))
    styles.add(ParagraphStyle('CoreSubtitle', parent=styles['Normal'], fontName='Helvetica', fontSize=9, leading=12, textColor=MUTED, alignment=TA_CENTER, spaceAfter=16))
    styles.add(ParagraphStyle('Section', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=12, leading=15, textColor=PLUM, spaceBefore=11, spaceAfter=7))
    styles.add(ParagraphStyle('Small', parent=styles['Normal'], fontName='Helvetica', fontSize=8, leading=10, textColor=MUTED))
    styles.add(ParagraphStyle('Body', parent=styles['Normal'], fontName='Helvetica', fontSize=9, leading=12, textColor=PLUM))
    styles.add(ParagraphStyle('Table', parent=styles['Normal'], fontName='Helvetica', fontSize=8, leading=10, textColor=PLUM))
    return styles


def _p(value, style):
    return Paragraph(escape(str(value or '')), style)


def _header(story, title, subtitle, styles):
    story.append(_p('Sambilila Core', styles['CoreSubtitle']))
    story.append(_p(title, styles['CoreTitle']))
    story.append(_p(subtitle, styles['CoreSubtitle']))


def _student_report_story(report_card, styles):
    student = report_card.student
    rows = build_grade_rows(report_card)
    average = report_card_average(report_card, rows)
    class_name = report_card.class_obj.get_full_name()
    story = []
    _header(
        story,
        'Student Report Card',
        f'{student.user.get_full_name()} · {report_card.get_term_display()} {report_card.year} · Published',
        styles,
    )
    meta = [
        [_p('Student', styles['Small']), _p(student.user.get_full_name(), styles['Body']), _p('Student ID', styles['Small']), _p(student.student_id, styles['Body'])],
        [_p('Class', styles['Small']), _p(class_name, styles['Body']), _p('Average', styles['Small']), _p(f'{float(average):.2f}%' if average is not None else 'Not available', styles['Body'])],
        [_p('Class rank', styles['Small']), _p(report_card.rank or 'Not recorded', styles['Body']), _p('Status', styles['Small']), _p('Published', styles['Body'])],
    ]
    meta_table = Table(meta, colWidths=[24*mm, 62*mm, 24*mm, 62*mm])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), SOFT), ('BOX', (0, 0), (-1, -1), .5, LINE),
        ('INNERGRID', (0, 0), (-1, -1), .35, LINE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 8), ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))
    story.extend([meta_table, Spacer(1, 8), _p('Subject results', styles['Section'])])
    data = [[_p('Subject', styles['Table']), _p('Test', styles['Table']), _p('Assignment', styles['Table']), _p('Mid-term', styles['Table']), _p('Final', styles['Table']), _p('Average', styles['Table']), _p('Grade', styles['Table'])]]
    for row in rows:
        data.append([_p(row['subject'], styles['Table']), _p(row['TEST'] if row['TEST'] is not None else '-', styles['Table']), _p(row['ASSIGNMENT'] if row['ASSIGNMENT'] is not None else '-', styles['Table']), _p(row['MIDTERM'] if row['MIDTERM'] is not None else '-', styles['Table']), _p(row['FINAL'] if row['FINAL'] is not None else '-', styles['Table']), _p(f"{row['average']:.1f}%" if row['average'] is not None else '-', styles['Table']), _p(row['letter'], styles['Table'])])
    if not rows:
        data.append([_p('No subject results have been recorded.', styles['Table']), '', '', '', '', '', ''])
    table = Table(data, colWidths=[45*mm, 20*mm, 25*mm, 23*mm, 20*mm, 25*mm, 18*mm], repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PLUM), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('BOX', (0, 0), (-1, -1), .5, LINE), ('INNERGRID', (0, 0), (-1, -1), .35, LINE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 6), ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(table)
    if report_card.class_teacher_remarks or report_card.head_teacher_remarks:
        story.append(_p('Remarks', styles['Section']))
        remarks = []
        if report_card.class_teacher_remarks:
            remarks.append([_p("Class teacher's remarks", styles['Small']), _p(report_card.class_teacher_remarks, styles['Body'])])
        if report_card.head_teacher_remarks:
            remarks.append([_p("Head teacher's remarks", styles['Small']), _p(report_card.head_teacher_remarks, styles['Body'])])
        remarks_table = Table(remarks, colWidths=[45*mm, 130*mm])
        remarks_table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), SOFT), ('BOX', (0, 0), (-1, -1), .5, LINE), ('INNERGRID', (0, 0), (-1, -1), .35, LINE), ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 7), ('RIGHTPADDING', (0, 0), (-1, -1), 7), ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 7)]))
        story.append(remarks_table)
    story.append(Spacer(1, 18))
    story.append(_p('Generated by Sambilila Core. Please contact the school office if you have questions about this report.', styles['Small']))
    return story


def build_report_card_pdf(report_cards, title='Student Report Cards'):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=14*mm, bottomMargin=14*mm, title=title, author='Sambilila Core')
    styles = _styles()
    story = []
    if not report_cards:
        _header(story, title, 'No published report cards are available for the selected scope.', styles)
        story.append(Spacer(1, 20))
        story.append(_p('Please contact the grade teacher or school office for an update.', styles['Body']))
    else:
        for index, report_card in enumerate(report_cards):
            story.extend(_student_report_story(report_card, styles))
            if index < len(report_cards) - 1:
                story.append(PageBreak())
    doc.build(story)
    return buffer.getvalue()


def build_class_list_pdf(classes, title='Class List'):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=14*mm, bottomMargin=14*mm, title=title, author='Sambilila Core')
    styles = _styles()
    story = []
    _header(story, title, 'Generated by Sambilila Core', styles)
    total = sum(class_obj.students.count() for class_obj in classes)
    story.append(_p(f'{len(classes)} class(es) · {total} active student(s)', styles['Body']))
    story.append(Spacer(1, 12))
    for class_index, class_obj in enumerate(classes):
        story.append(_p(class_obj.get_full_name(), styles['Section']))
        data = [[_p('#', styles['Table']), _p('Student ID', styles['Table']), _p('Student name', styles['Table']), _p('Gender', styles['Table'])]]
        students = class_obj.students.filter(is_active=True).select_related('user').order_by('student_id')
        for index, student in enumerate(students, start=1):
            data.append([_p(index, styles['Table']), _p(student.student_id, styles['Table']), _p(student.user.get_full_name(), styles['Table']), _p(student.get_gender_display(), styles['Table'])])
        if len(data) == 1:
            data.append([_p('-', styles['Table']), _p('-', styles['Table']), _p('No active students recorded.', styles['Table']), _p('-', styles['Table'])])
        table = Table(data, colWidths=[12*mm, 35*mm, 100*mm, 28*mm], repeatRows=1)
        table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), PLUM), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white), ('BOX', (0, 0), (-1, -1), .5, LINE), ('INNERGRID', (0, 0), (-1, -1), .35, LINE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 6), ('RIGHTPADDING', (0, 0), (-1, -1), 6), ('TOPPADDING', (0, 0), (-1, -1), 5), ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]))
        story.append(table)
        if class_index < len(classes) - 1:
            story.append(Spacer(1, 12))
    doc.build(story)
    return buffer.getvalue()
