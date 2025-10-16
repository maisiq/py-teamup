from django import forms
from django.db.models import Q

from .models import Task


class TaskCreationForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "description", "project", "deadline_at", "executors"]
        widgets = {
            "deadline_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        # Фильтруем проекты, чтобы показывать только те, где пользователь является участником
        if self.user:
            self.fields["project"].queryset = self.fields["project"].queryset.filter(
                Q(members=self.user) | Q(team__admin=self.user)
            ).distinct()

            self.fields["executors"].queryset = self.fields["executors"].queryset.filter(
                as_member_teams__in=self.user.as_owner_teams.all()
            ).distinct()

        for field in self.fields.values():
            if isinstance(field, forms.ChoiceField):
                field.widget.attrs.update({"class": "form-select"})
            else:
                field.widget.attrs.update({"class": "form-control"})
