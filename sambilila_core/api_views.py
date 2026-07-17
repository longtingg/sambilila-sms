from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from students.models import Student

@login_required
def get_students_by_class(request):
    class_id = request.GET.get('class_id')
    if not class_id:
        return JsonResponse({'error': 'Class ID required'}, status=400)
    
    students = Student.objects.filter(
        current_class_id=class_id, 
        is_active=True
    ).select_related('user')
    
    data = {
        'students': [
            {
                'id': student.id,
                'name': student.user.get_full_name(),
                'student_id': student.student_id
            }
            for student in students
        ]
    }
    
    return JsonResponse(data)
