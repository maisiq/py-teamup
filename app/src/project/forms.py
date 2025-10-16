from django import forms

from .models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["name", "team", "members"]

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        if self.user:
            # Фильтруем команды, чтобы показывать только те, где пользователь является админом
            self.fields["team"].queryset = self.fields["team"].queryset.filter(admin=self.user)

            # По умолчанию пользователь и так будет в списке участников проекта
            # Предлагать только пользователей, которые имеют общую команду с создателем
            self.fields["members"].queryset = self.fields["members"].queryset.filter(
                as_member_teams__in=self.user.as_owner_teams.all()
            ).distinct().exclude(id=self.user.id)

        self.fields["name"].widget.attrs.update({
            "class": "form-control",
            "placeholder": "Введите название проекта"
        })
        self.fields["team"].widget.attrs.update({
            "class": "form-control"
        })
        self.fields["members"].widget.attrs.update({
            "class": "form-control"
        })
        self.fields["members"].required = False

    def save(self, commit=True):
        project = super().save(commit=False)

        if commit:
            project.save()
            # Добавляем текущего пользователя к участникам
            if self.user:
                project.members.add(self.user)
            self.save_m2m()
        return project
