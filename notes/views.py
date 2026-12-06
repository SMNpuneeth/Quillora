from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from django.urls import reverse

from .models import Question, Subject


def subjects_library(request):
    search_query = (request.GET.get('q') or request.GET.get('search') or '').strip()

    subjects = Subject.objects.annotate(question_count=Count('questions')).order_by('name')

    if search_query:
        subjects = subjects.filter(
            Q(name__icontains=search_query)
            | Q(subtitle__icontains=search_query)
            | Q(description__icontains=search_query)
        )

    subject_count = Subject.objects.count()
    total_questions = Question.objects.count()

    if not subjects.exists():
        if search_query:
            messages.error(request, f'No subjects matched "{search_query}".')
        else:
            messages.error(request, 'No subjects were found. Add your first subject book.')

    return render(request, 'subjects_library.html', {
        'subjects': subjects,
        'subject_count': subject_count,
        'total_questions': total_questions,
        'search_query': search_query,
    })


def add_subject(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        subtitle = request.POST.get('subtitle', '').strip()
        description = request.POST.get('description', '').strip()
        icon = request.POST.get('icon', '').strip()

        if not name:
            messages.error(request, 'Subject name is required.')
            return redirect('subjects_library')

        if Subject.objects.filter(name__iexact=name).exists():
            messages.error(request, f'Subject "{name}" already exists.')
            return redirect('subjects_library')

        Subject.objects.create(
            name=name,
            subtitle=subtitle or None,
            description=description or None,
            icon=icon or None,
        )
        messages.success(request, 'Subject added successfully.')
    return redirect('subjects_library')


def update_subject(request, subject_id):
    try:
        subject = Subject.objects.get(id=subject_id)
    except Subject.DoesNotExist:
        messages.error(request, 'The requested subject was not found.')
        return redirect('subjects_library')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        subtitle = request.POST.get('subtitle', '').strip()
        description = request.POST.get('description', '').strip()
        icon = request.POST.get('icon', '').strip()

        if not name:
            messages.error(request, 'Subject name cannot be empty.')
            return redirect('subjects_library')

        if Subject.objects.filter(name__iexact=name).exclude(id=subject.id).exists():
            messages.error(request, f'Subject "{name}" already exists.')
            return redirect('subjects_library')

        subject.name = name
        subject.subtitle = subtitle or None
        subject.description = description or None
        subject.icon = icon or None
        subject.save()
        messages.success(request, 'Subject updated successfully.')

    return redirect('subjects_library')


def delete_subject(request, subject_id):
    try:
        subject = Subject.objects.get(id=subject_id)
    except Subject.DoesNotExist:
        messages.error(request, 'The requested subject was not found.')
        return redirect('subjects_library')

    if request.method == 'POST':
        subject.delete()
        messages.success(request, 'Subject deleted successfully.')
    else:
        messages.error(request, 'Invalid request method for deleting a subject.')
    return redirect('subjects_library')


def subject_reader(request, subject_id):
    try:
        subject = Subject.objects.get(id=subject_id)
    except Subject.DoesNotExist:
        messages.error(request, 'The requested subject was not found.')
        return render(request, 'subject_reader.html', {
            'subject': None,
            'questions': [],
            'selected_question': None,
            'search_query': '',
        }, status=404)

    questions = subject.questions.all().order_by('id')
    search_query = (request.GET.get('q') or request.GET.get('search') or '').strip()

    if search_query:
        questions = questions.filter(
            Q(question__icontains=search_query)
            | Q(category__icontains=search_query)
            | Q(answer__icontains=search_query)
        )

    selected_id = request.GET.get('question')
    selected_question = None

    if selected_id:
        try:
            selected_question = questions.get(id=selected_id)
        except (Question.DoesNotExist, ValueError):
            messages.error(request, 'The selected question was not found.')
            selected_question = questions.first()
    else:
        selected_question = questions.first()

    if not questions.exists():
        if search_query:
            messages.error(request, f'No questions matched "{search_query}".')
        else:
            messages.error(request, 'No questions found in this subject yet.')

    return render(request, 'subject_reader.html', {
        'subject': subject,
        'questions': questions,
        'selected_question': selected_question,
        'search_query': search_query,
    })


def add_question(request, subject_id):
    try:
        subject = Subject.objects.get(id=subject_id)
    except Subject.DoesNotExist:
        messages.error(request, 'The requested subject was not found.')
        return redirect('subjects_library')

    if request.method == 'POST':
        category = request.POST.get('category', '').strip()
        question_text = request.POST.get('question', '').strip()
        answer = request.POST.get('answer', '').strip()
        code_example = request.POST.get('code_example', '').strip()
        code_language = request.POST.get('code_language', '').strip()

        if not category or not question_text or not answer:
            messages.error(request, 'Category, question, and answer are required.')
            return redirect('subject_reader', subject_id=subject.id)

        new_question = Question.objects.create(
            subject=subject,
            category=category,
            question=question_text,
            answer=answer,
            code_example=code_example or None,
            code_language=code_language or None,
        )
        messages.success(request, 'Question added successfully.')
        reader_url = reverse('subject_reader', kwargs={'subject_id': subject.id})
        return redirect(f'{reader_url}?question={new_question.id}')

    return redirect('subject_reader', subject_id=subject.id)


def update_question(request, subject_id, question_id):
    try:
        subject = Subject.objects.get(id=subject_id)
        question_obj = Question.objects.get(id=question_id, subject=subject)
    except (Subject.DoesNotExist, Question.DoesNotExist):
        messages.error(request, 'The requested question was not found.')
        return redirect('subjects_library')

    if request.method == 'POST':
        category = request.POST.get('category', '').strip()
        question_text = request.POST.get('question', '').strip()
        answer = request.POST.get('answer', '').strip()
        code_example = request.POST.get('code_example', '').strip()
        code_language = request.POST.get('code_language', '').strip()

        if not category or not question_text or not answer:
            messages.error(request, 'Category, question, and answer are required.')
            reader_url = reverse('subject_reader', kwargs={'subject_id': subject.id})
            return redirect(f'{reader_url}?question={question_obj.id}')

        question_obj.category = category
        question_obj.question = question_text
        question_obj.answer = answer
        question_obj.code_example = code_example or None
        question_obj.code_language = code_language or None
        question_obj.save()

        messages.success(request, 'Question updated successfully.')
        reader_url = reverse('subject_reader', kwargs={'subject_id': subject.id})
        return redirect(f'{reader_url}?question={question_obj.id}')

    return redirect('subject_reader', subject_id=subject.id)


def delete_question(request, subject_id, question_id):
    try:
        subject = Subject.objects.get(id=subject_id)
        question_obj = Question.objects.get(id=question_id, subject=subject)
    except (Subject.DoesNotExist, Question.DoesNotExist):
        messages.error(request, 'The requested question was not found.')
        return redirect('subjects_library')

    if request.method == 'POST':
        selected_id = request.POST.get('selected_question') or request.GET.get('question')
        was_selected = str(question_obj.id) == str(selected_id)

        question_obj.delete()
        messages.success(request, 'Question deleted successfully.')

        reader_url = reverse('subject_reader', kwargs={'subject_id': subject.id})
        if selected_id and not was_selected:
            return redirect(f'{reader_url}?question={selected_id}')

        next_question = subject.questions.order_by('id').first()
        if next_question:
            return redirect(f'{reader_url}?question={next_question.id}')
        return redirect('subject_reader', subject_id=subject.id)

    messages.error(request, 'Invalid request method for deleting a question.')
    return redirect('subject_reader', subject_id=subject.id)
