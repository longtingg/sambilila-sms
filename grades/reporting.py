from collections import OrderedDict

from .models import Grade, ReportCard


def latest_published_report_card(student):
    return (
        ReportCard.objects.filter(student=student, is_published=True)
        .select_related('class_obj')
        .order_by('-year', '-term', '-updated_at')
        .first()
    )


def grade_letter(score):
    score = float(score or 0)
    if score >= 80:
        return 'A'
    if score >= 70:
        return 'B'
    if score >= 60:
        return 'C'
    if score >= 50:
        return 'D'
    return 'F'


def build_grade_rows(report_card):
    if not report_card:
        return []

    grades = (
        Grade.objects.filter(
            student=report_card.student,
            class_obj=report_card.class_obj,
            term=report_card.term,
        )
        .select_related('subject')
        .order_by('subject__name', 'grade_type')
    )
    subjects = OrderedDict()
    for grade in grades:
        row = subjects.setdefault(
            grade.subject_id,
            {
                'subject': grade.subject.name,
                'TEST': None,
                'ASSIGNMENT': None,
                'MIDTERM': None,
                'FINAL': None,
            },
        )
        row[grade.grade_type] = grade.score

    rows = []
    for row in subjects.values():
        scores = [row[key] for key in ('TEST', 'ASSIGNMENT', 'MIDTERM', 'FINAL') if row[key] is not None]
        row['average'] = sum(float(score) for score in scores) / len(scores) if scores else None
        row['letter'] = grade_letter(row['average']) if row['average'] is not None else '—'
        rows.append(row)
    return rows


def report_card_average(report_card, grade_rows):
    if report_card and report_card.average_score is not None:
        return report_card.average_score
    scores = [row['average'] for row in grade_rows if row['average'] is not None]
    return sum(scores) / len(scores) if scores else None
