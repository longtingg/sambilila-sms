from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.db import models
from accounts.models import AuditLog
from courses.models import Class, Subject, ClassSubject
from students.models import Student
from teachers.models import Teacher

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed the database with initial data for Sambilila School Management System'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting database seeding...')

        # Create default users
        self.create_users()

        # Create subjects
        self.create_subjects()

        # Create classes
        self.create_classes()

        # Create students
        self.create_students()

        # Create teachers
        self.create_teachers()

        # Assign class subjects
        self.assign_class_subjects()

        self.stdout.write(self.style.SUCCESS('Database seeding completed successfully!'))

    def create_users(self):
        self.stdout.write('Creating default users...')

        # Admin user with password "root"
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@sambilila.edu.zm',
                password='root',
                first_name='System',
                last_name='Administrator',
                role='admin',
                is_staff=True,
                is_superuser=True
            )
            AuditLog.objects.create(
                user=admin,
                action='CREATE',
                description='Admin user created during system initialization'
            )
            self.stdout.write(self.style.SUCCESS('  Created admin user (username: admin, password: root)'))
        else:
            # Update existing admin password to "root"
            admin = User.objects.get(username='admin')
            admin.set_password('root')
            admin.save()
            self.stdout.write(self.style.WARNING('  Admin user already exists. Password updated to "root"'))

        # Teacher users
        if not User.objects.filter(username='teacher1').exists():
            teacher1 = User.objects.create_user(
                username='teacher1',
                email='teacher1@sambilila.edu.zm',
                password='Teacher@1234',
                first_name='John',
                last_name='Banda',
                role='teacher',
            )
            teacher1._plain_phone = '+260977123456'
            teacher1._plain_nrc = '123456/78/9'
            teacher1.save()

            AuditLog.objects.create(
                user=teacher1,
                action='CREATE',
                description='Teacher user created during system initialization'
            )
            self.stdout.write('  Created teacher1 user (password: Teacher@1234)')

        if not User.objects.filter(username='teacher2').exists():
            teacher2 = User.objects.create_user(
                username='teacher2',
                email='teacher2@sambilila.edu.zm',
                password='Teacher@1234',
                first_name='Mary',
                last_name='Phiri',
                role='teacher',
            )
            teacher2._plain_phone = '+260966987654'
            teacher2._plain_nrc = '987654/32/1'
            teacher2.save()

            AuditLog.objects.create(
                user=teacher2,
                action='CREATE',
                description='Teacher user created during system initialization'
            )
            self.stdout.write('  Created teacher2 user (password: Teacher@1234)')

        # Student users
        if not User.objects.filter(username='student1').exists():
            student1 = User.objects.create_user(
                username='student1',
                email='musonda.chawe@sambilila.edu.zm',
                password='Student@1234',
                first_name='Musonda',
                last_name='Chawe',
                role='student',
            )
            student1._plain_phone = '+260955111222'
            student1._plain_nrc = '244091/04/6'
            student1.save()

            AuditLog.objects.create(
                user=student1,
                action='CREATE',
                description='Student user created during system initialization'
            )
            self.stdout.write('  Created student1 user - Musonda Chawe (password: Student@1234)')

        if not User.objects.filter(username='student2').exists():
            student2 = User.objects.create_user(
                username='student2',
                email='munakeeka.choolwe@sambilila.edu.zm',
                password='Student@1234',
                first_name='Munakeeka',
                last_name='Choolwe',
                role='student',
            )
            student2._plain_phone = '+260966333444'
            student2._plain_nrc = '245678/12/3'
            student2.save()

            AuditLog.objects.create(
                user=student2,
                action='CREATE',
                description='Student user created during system initialization'
            )
            self.stdout.write('  Created student2 user - Munakeeka Choolwe (password: Student@1234)')

        if not User.objects.filter(username='student3').exists():
            student3 = User.objects.create_user(
                username='student3',
                email='sikalyuta.chilala@sambilila.edu.zm',
                password='Student@1234',
                first_name='Sikalyuta',
                last_name='Chilala',
                role='student',
            )
            student3._plain_phone = '+260977555666'
            student3._plain_nrc = '246789/45/6'
            student3.save()

            AuditLog.objects.create(
                user=student3,
                action='CREATE',
                description='Student user created during system initialization'
            )
            self.stdout.write('  Created student3 user - Sikalyuta Chilala (password: Student@1234)')

    def create_subjects(self):
        self.stdout.write('Creating subjects...')

        # STEM Subjects
        stem_subjects = [
            ('MATHEMATICS', 'Mathematics', 'STEM', 'Core mathematics for STEM students'),
            ('PHYSICS', 'Physics', 'STEM', 'Physics for STEM students'),
            ('CHEMISTRY', 'Chemistry', 'STEM', 'Chemistry for STEM students'),
            ('BIOLOGY', 'Biology', 'STEM', 'Biology for STEM students'),
            ('ADDITIONAL_MATHEMATICS', 'Additional Mathematics', 'STEM', 'Advanced mathematics for STEM students'),
            ('COMPUTER_STUDIES', 'Computer Studies', 'STEM', 'Computer studies for STEM students'),
            ('ICT', 'ICT', 'STEM', 'Information and Communication Technology'),
        ]

        for code, name, category, description in stem_subjects:
            Subject.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'category': category,
                    'description': description,
                    'is_core': True
                }
            )

        # Regular Subjects
        regular_subjects = [
            ('ENGLISH_LANGUAGE', 'English Language', 'REGULAR', 'English language studies'),
            ('INTEGRATED_SCIENCE', 'Integrated Science', 'REGULAR', 'General science for regular students'),
            ('CIVIC_EDUCATION', 'Civic Education', 'REGULAR', 'Civic education and citizenship'),
            ('GEOGRAPHY', 'Geography', 'REGULAR', 'Geography studies'),
            ('HISTORY', 'History', 'REGULAR', 'History studies'),
            ('BUSINESS_STUDIES', 'Business Studies', 'REGULAR', 'Business and entrepreneurship studies'),
            ('ART_AND_DESIGN', 'Art & Design', 'REGULAR', 'Art and design studies'),
        ]

        for code, name, category, description in regular_subjects:
            Subject.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'category': category,
                    'description': description,
                    'is_core': True
                }
            )

        # Update common subjects category
        common_codes = ['MATHEMATICS', 'ENGLISH_LANGUAGE', 'ICT', 'CIVIC_EDUCATION']
        Subject.objects.filter(code__in=common_codes).update(category='COMMON')

        self.stdout.write(f'  Created/Updated {Subject.objects.count()} subjects')

    def create_classes(self):
        self.stdout.write('Creating classes...')

        teacher1 = User.objects.filter(username='teacher1').first()
        teacher2 = User.objects.filter(username='teacher2').first()

        classes_data = [
            {'grade': '8', 'stream': 'REGULAR', 'section': 'A', 'teacher': teacher1},
            {'grade': '9', 'stream': 'REGULAR', 'section': 'A', 'teacher': teacher2},
            {'grade': '10', 'stream': 'STEM', 'section': 'A', 'teacher': teacher1},
            {'grade': '10', 'stream': 'REGULAR', 'section': 'A', 'teacher': teacher2},
            {'grade': '11', 'stream': 'STEM', 'section': 'A', 'teacher': teacher1},
            {'grade': '11', 'stream': 'ARTS', 'section': 'B', 'teacher': teacher2},
            {'grade': '12', 'stream': 'STEM', 'section': 'A', 'teacher': teacher1},
            {'grade': '12', 'stream': 'REGULAR', 'section': 'A', 'teacher': teacher2},
        ]

        for data in classes_data:
            name = f"Grade {data['grade']} {data['stream']}"
            if data.get('section'):
                name += f" ({data['section']})"

            class_obj, created = Class.objects.get_or_create(
                name=name,
                defaults={
                    'grade': data['grade'],
                    'stream': data['stream'],
                    'section': data.get('section', ''),
                    'class_teacher': data['teacher'],
                    'capacity': 40,
                    'room_number': f'R{data["grade"]}{data["stream"][0]}{data.get("section", "A")}'
                }
            )
            if created:
                self.stdout.write(f'  Created class: {name}')
            else:
                self.stdout.write(f'  Class already exists: {name}')

    def create_students(self):
        self.stdout.write('Creating student profiles...')

        student_users = User.objects.filter(role='student')
        class_10_stem = Class.objects.filter(grade='10', stream='STEM').first()

        for user in student_users:
            if not Student.objects.filter(user=user).exists():
                student = Student.objects.create(
                    user=user,
                    current_class=class_10_stem,
                    gender='M' if user.first_name in ['Musonda', 'Sikalyuta'] else 'F',
                    enrollment_date=timezone.now().date()
                )
                student._plain_guardian_name = f'Guardian of {user.first_name}'
                student._plain_guardian_phone = '+260977888999'
                student._plain_guardian_email = f'guardian.{user.first_name.lower()}@email.com'
                student.save()

                self.stdout.write(f'  Created student profile for {user.get_full_name()} ({student.student_id})')

    def create_teachers(self):
        self.stdout.write('Creating teacher profiles...')

        teacher_users = User.objects.filter(role='teacher')

        for user in teacher_users:
            if not Teacher.objects.filter(user=user).exists():
                teacher = Teacher.objects.create(
                    user=user,
                    qualification='BACHELORS',
                    specialization='Mathematics and Physics' if user.username == 'teacher1' else 'English and History',
                    teaching_experience_years=5,
                    joining_date=timezone.now().date()
                )
                self.stdout.write(f'  Created teacher profile for {user.get_full_name()} ({teacher.employee_id})')

    def assign_class_subjects(self):
        self.stdout.write('Assigning subjects to classes...')

        teacher1 = User.objects.filter(username='teacher1').first()
        teacher2 = User.objects.filter(username='teacher2').first()

        for class_obj in Class.objects.all():
            # Common subjects for all classes
            common_subjects = Subject.objects.filter(category='COMMON', is_active=True)
            for subject in common_subjects:
                ClassSubject.objects.get_or_create(
                    class_obj=class_obj,
                    subject=subject,
                    defaults={
                        'teacher': teacher1 if subject.code in ['MATHEMATICS', 'ICT'] else teacher2,
                        'periods_per_week': 4 if subject.code in ['MATHEMATICS', 'ENGLISH_LANGUAGE'] else 3
                    }
                )

            # Stream-specific subjects
            if class_obj.stream == 'STEM':
                stream_subjects = Subject.objects.filter(category='STEM', is_active=True).exclude(
                    code__in=['MATHEMATICS', 'ICT']
                )
            elif class_obj.stream == 'REGULAR':
                stream_subjects = Subject.objects.filter(category='REGULAR', is_active=True).exclude(
                    code__in=['ENGLISH_LANGUAGE', 'CIVIC_EDUCATION']
                )
            elif class_obj.stream == 'ARTS':
                stream_subjects = Subject.objects.filter(
                    models.Q(category='REGULAR') | models.Q(code='ART_AND_DESIGN'),
                    is_active=True
                ).exclude(
                    code__in=['ENGLISH_LANGUAGE', 'CIVIC_EDUCATION', 'MATHEMATICS', 'ICT']
                )
            else:
                stream_subjects = Subject.objects.none()

            for subject in stream_subjects:
                ClassSubject.objects.get_or_create(
                    class_obj=class_obj,
                    subject=subject,
                    defaults={
                        'teacher': teacher1 if subject.code in ['PHYSICS', 'CHEMISTRY', 'BIOLOGY', 'ADDITIONAL_MATHEMATICS'] else teacher2,
                        'periods_per_week': 4 if subject.code in ['PHYSICS', 'CHEMISTRY', 'BIOLOGY', 'ADDITIONAL_MATHEMATICS'] else 3
                    }
                )

            self.stdout.write(f'  Assigned subjects to {class_obj.name}')

        self.stdout.write(f'  Created {ClassSubject.objects.count()} class-subject assignments')