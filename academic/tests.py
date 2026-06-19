from django.test import TestCase
from django.urls import reverse

from users.models import User
from .models import Student, Teacher, Course, Class, Exam, Grade


class GradeCRUDTest(TestCase):
	def setUp(self):
		# create teacher user
		self.teacher = User.objects.create_user(username='tuser', email='tuser@example.com', password='Pass1234', role='teacher')
		# create student user and Student
		self.student_user = User.objects.create_user(username='suser', email='suser@example.com', password='Pass1234', role='student')
		self.student = Student.objects.create(user=self.student_user, date_of_birth='2008-01-01', address='Rue')
		# create class and course
		self.school_class = Class.objects.create(name='6A', year=2024)
		self.course = Course.objects.create(name='Math', teacher=Teacher.objects.create(user=self.teacher))
		# create exam
		self.exam = Exam.objects.create(course=self.course, school_class=self.school_class, title='Contrôle 1', exam_date='2024-09-01', max_score=20)

	def test_teacher_can_create_grade(self):
		self.client.login(username='tuser', password='Pass1234')
		url = reverse('academic:grade_create')
		data = {
			'student': self.student.pk,
			'exam': self.exam.pk,
			'score': '15.5',
			'comment': 'Bien',
		}
		response = self.client.post(url, data)
		self.assertEqual(response.status_code, 302)
		self.assertTrue(Grade.objects.filter(student=self.student, exam=self.exam).exists())


class CourseAndClassPermissionsTest(TestCase):
	def setUp(self):
		# admin, teacher, student
		self.admin = User.objects.create_user(username='admin1', email='admin1@example.com', password='Pass1234', role='admin')
		self.teacher = User.objects.create_user(username='tuser2', email='tuser2@example.com', password='Pass1234', role='teacher')
		self.student = User.objects.create_user(username='suser2', email='suser2@example.com', password='Pass1234', role='student')

		# related teacher record
		self.teacher_obj = Teacher.objects.create(user=self.teacher)

	def test_teacher_can_create_course(self):
		self.client.login(username='tuser2', password='Pass1234')
		url = reverse('academic:course_create')
		data = {
			'name': 'Physique',
			'teacher': self.teacher_obj.pk,
			'description': 'Cours de physique',
		}
		response = self.client.post(url, data)
		self.assertEqual(response.status_code, 302)
		self.assertTrue(Course.objects.filter(name='Physique').exists())

	def test_student_cannot_create_course(self):
		self.client.login(username='suser2', password='Pass1234')
		url = reverse('academic:course_create')
		response = self.client.post(url, {'name': 'Chimie'})
		self.assertEqual(response.status_code, 403)

	def test_admin_can_create_class_but_teacher_cannot(self):
		# admin creates class
		self.client.login(username='admin1', password='Pass1234')
		url = reverse('academic:class_create')
		data = {'name': '5B', 'year': 2024}
		response = self.client.post(url, data)
		self.assertEqual(response.status_code, 302)
		self.assertTrue(Class.objects.filter(name='5B').exists())

		# teacher should be forbidden to create class
		self.client.logout()
		self.client.login(username='tuser2', password='Pass1234')
		response2 = self.client.post(url, data)
		self.assertEqual(response2.status_code, 403)
