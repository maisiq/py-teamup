from django import forms

from .models import Team


class TeamCreationForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ["name", "members"]

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        self.fields["name"].widget.attrs.update({
            "class": "form-control",
            "placeholder": "Введите название команды"
        })
        self.fields["members"].widget.attrs.update({
            "class": "form-select",
        })

        # Пользователь по умолчанию участник команды
        if self.user:
            self.fields["members"].queryset = self.fields["members"].queryset.exclude(id=self.user.id)

    def save(self, commit=True):
        """Сохраняем проект и добавляем текущего пользователя как участника"""
        team = super().save(commit=False)

        if commit:
            team.save()
            # Добавляем текущего пользователя к участникам
            if self.user:
                team.members.add(self.user)
            self.save_m2m()
        return team
