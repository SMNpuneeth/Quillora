from django.test import TestCase
from django.urls import reverse

from .models import Question, Subject


class SubjectViewsTests(TestCase):
    def setUp(self):
        self.subject = Subject.objects.create(
            name='Python',
            subtitle='Core Language & OOP',
            description='Data types, decorators, and generators.',
            icon='code',
        )
        self.question = Question.objects.create(
            subject=self.subject,
            category='Core Basics',
            question='What is Python?',
            answer='A high-level interpreted programming language.',
            code_example='print("Hello, Quillora")',
            code_language='Python',
        )

    def test_subjects_library_home_page(self):
        response = self.client.get(reverse('subjects_library'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Python')
        self.assertEqual(response.context['subject_count'], 1)
        self.assertEqual(response.context['total_questions'], 1)

    def test_subjects_library_search(self):
        django_subj = Subject.objects.create(name='Django', subtitle='Models & Views')
        response = self.client.get(reverse('subjects_library'), {'q': 'django'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['subjects']), [django_subj])
        self.assertNotContains(response, 'Data types, decorators, and generators.')

    def test_add_subject_success_and_validation(self):
        empty_res = self.client.post(reverse('add_subject'), {'name': ''})
        self.assertEqual(empty_res.status_code, 302)
        self.assertEqual(Subject.objects.count(), 1)

        dup_res = self.client.post(reverse('add_subject'), {'name': 'python'})
        self.assertEqual(dup_res.status_code, 302)
        self.assertEqual(Subject.objects.count(), 1)

        ok_res = self.client.post(reverse('add_subject'), {
            'name': 'PostgreSQL',
            'subtitle': 'Relational Queries',
            'description': 'Joins and indexing.',
            'icon': 'database',
        })
        self.assertEqual(ok_res.status_code, 302)
        self.assertTrue(Subject.objects.filter(name='PostgreSQL').exists())

    def test_update_subject(self):
        response = self.client.post(
            reverse('update_subject', args=[self.subject.id]),
            {
                'name': 'Python 3',
                'subtitle': 'Updated Focus',
                'description': 'Updated description',
                'icon': 'terminal',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.subject.refresh_from_db()
        self.assertEqual(self.subject.name, 'Python 3')
        self.assertEqual(self.subject.subtitle, 'Updated Focus')

    def test_delete_subject_requires_post(self):
        get_res = self.client.get(reverse('delete_subject', args=[self.subject.id]))
        self.assertEqual(get_res.status_code, 302)
        self.assertTrue(Subject.objects.filter(id=self.subject.id).exists())

        post_res = self.client.post(reverse('delete_subject', args=[self.subject.id]))
        self.assertEqual(post_res.status_code, 302)
        self.assertFalse(Subject.objects.filter(id=self.subject.id).exists())


class QuestionViewsTests(TestCase):
    def setUp(self):
        self.subject = Subject.objects.create(name='Django', subtitle='Web Framework')
        self.q1 = Question.objects.create(
            subject=self.subject,
            category='Models',
            question='What is a Model?',
            answer='A Python class representing a database table.',
        )
        self.q2 = Question.objects.create(
            subject=self.subject,
            category='Views',
            question='What is an FBV?',
            answer='A Function-Based View in Django.',
        )

    def test_subject_reader_displays_questions_and_selection(self):
        response = self.client.get(
            reverse('subject_reader', args=[self.subject.id]),
            {'question': self.q2.id},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['selected_question'], self.q2)
        self.assertContains(response, 'What is an FBV?')

    def test_subject_reader_missing_subject_returns_404(self):
        response = self.client.get(reverse('subject_reader', args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_subject_reader_filter(self):
        response = self.client.get(
            reverse('subject_reader', args=[self.subject.id]),
            {'q': 'FBV'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['questions']), [self.q2])

    def test_add_question(self):
        response = self.client.post(
            reverse('add_question', args=[self.subject.id]),
            {
                'category': 'URLs',
                'question': 'How does path() work?',
                'answer': 'Maps a URL pattern to a view function.',
                'code_example': "path('', views.home)",
                'code_language': 'Python',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.subject.questions.count(), 3)

    def test_update_question(self):
        response = self.client.post(
            reverse('update_question', args=[self.subject.id, self.q1.id]),
            {
                'category': 'ORM',
                'question': 'What is a Django Model?',
                'answer': 'Maps Python classes to SQL tables.',
                'code_example': 'class Note(models.Model): pass',
                'code_language': 'Python',
            },
        )
        self.assertEqual(response.status_code, 302)
        self.q1.refresh_from_db()
        self.assertEqual(self.q1.category, 'ORM')
        self.assertEqual(self.q1.question, 'What is a Django Model?')

    def test_delete_question_and_selection_fallback(self):
        response = self.client.post(
            reverse('delete_question', args=[self.subject.id, self.q1.id]),
            {'selected_question': self.q1.id},
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(f'question={self.q2.id}', response.url)
        self.assertFalse(Question.objects.filter(id=self.q1.id).exists())
