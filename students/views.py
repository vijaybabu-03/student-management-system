from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse, HttpResponse
import openpyxl

from .models import Student
from .forms import StudentForm


# ---------------- DASHBOARD ----------------
@login_required
def dashboard(request):
    total_students = Student.objects.filter(is_active=True).count()
    return render(request, 'students/dashboard.html', {
        'total_students': total_students
    })


# ---------------- STUDENT LIST (PAGINATION) ----------------
@login_required
def student_list(request):
    students_qs = Student.objects.filter(is_active=True).order_by('id')

    paginator = Paginator(students_qs, 7)   # ALWAYS 5 ROWS
    page_number = request.GET.get('page')
    students = paginator.get_page(page_number)

    return render(request, 'students/student_list.html', {
        'students': students
    })


# ---------------- LIVE SEARCH (AJAX) ----------------
@login_required
def student_search(request):
    query = request.GET.get('q', '').strip()

    students = Student.objects.filter(is_active=True)

    if query:
        students = students.filter(
            Q(name__icontains=query) |
            Q(roll_no__icontains=query) |
            Q(email__icontains=query) |
            Q(branch__icontains=query) |
            Q(phone__icontains=query)
        )

    students = students.order_by('id')[:5]   # LIMIT 5 RESULTS

    data = []
    for i, s in enumerate(students, start=1):
        data.append({
            'sno': i,
            'id': s.id,
            'roll_no': s.roll_no,
            'name': s.name,
            'email': s.email,
            'branch': s.branch,
            'year': s.year,
            'phone': s.phone,
        })

    return JsonResponse({'students': data})


# ---------------- CREATE ----------------
@login_required
def student_create(request):
    if not request.user.has_perm('students.add_student'):
        messages.error(request, "You have view-only access. Only administrators can add students.")
        return redirect('student_list')

    form = StudentForm(request.POST or None)

    if form.is_valid():
        form.save()
        messages.success(request, "Student added successfully.")
        return redirect('student_list')

    return render(request, 'students/student_form.html', {'form': form})


# ---------------- UPDATE ----------------
@login_required
def student_update(request, id):
    if not request.user.has_perm('students.change_student'):
        messages.error(request, "You have view-only access. Only administrators can edit students.")
        return redirect('student_list')

    student = get_object_or_404(Student, id=id)
    form = StudentForm(request.POST or None, instance=student)

    if form.is_valid():
        form.save()
        messages.success(request, "Student updated successfully.")
        return redirect('student_list')

    return render(request, 'students/student_form.html', {'form': form})


# ---------------- SOFT DELETE ----------------
@login_required
def student_delete(request, id):
    if not request.user.has_perm('students.delete_student'):
        messages.error(request, "You have view-only access. Only administrators can delete students.")
        return redirect('student_list')

    student = get_object_or_404(Student, id=id)

    if request.method == 'POST':
        student.is_active = False
        student.save()
        messages.warning(request, "Student deleted.")

    return redirect('student_list')


# ---------------- EXPORT TO EXCEL ----------------
@login_required
def export_students_excel(request):
    if not request.user.has_perm('students.view_student'):
        messages.error(request, "You don’t have permission to export data.")
        return redirect('student_list')

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Students"

    ws.append(['S.No', 'Roll No', 'Name', 'Email', 'Branch', 'Year', 'Phone'])

    students = Student.objects.filter(is_active=True).order_by('id')

    for i, s in enumerate(students, start=1):
        ws.append([
            i,
            s.roll_no,
            s.name,
            s.email,
            s.branch,
            s.year,
            s.phone
        ])

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=students.xlsx'
    wb.save(response)

    return response
