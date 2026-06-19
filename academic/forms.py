from django import forms

from .models import Absence, Exam, Grade


class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ["course", "school_class", "title", "exam_date", "max_score"]
        widgets = {
            "exam_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "max_score": forms.NumberInput(attrs={"class": "form-control"}),
            "course": forms.Select(attrs={"class": "form-control"}),
            "school_class": forms.Select(attrs={"class": "form-control"}),
        }


class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ["student", "exam", "score", "comment"]
        widgets = {
            "score": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "student": forms.Select(attrs={"class": "form-control"}),
            "exam": forms.Select(attrs={"class": "form-control"}),
        }


class AbsenceReportForm(forms.ModelForm):
    class Meta:
        model = Absence
        fields = ["course", "absence_date", "reason"]
        widgets = {
            "course": forms.Select(attrs={"class": "form-control"}),
            "absence_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }
