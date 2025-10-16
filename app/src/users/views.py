from django.contrib.auth import login, logout
from django.http import HttpRequest
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import FormView, View

from .forms import AuthenticationForm, CreateUserForm


class CreateUserView(FormView):
    form_class = CreateUserForm
    success_url = reverse_lazy("user:signin")
    template_name = "signup.html"

    def post(self, r: HttpRequest, *args, **kwargs):
        form = self.get_form()
        if form.is_valid():
            form.save()
            return redirect(self.get_success_url())
        return self.render_to_response({"form": form})

    def get(self, r: HttpRequest, *args, **kwargs):
        form = self.get_form()
        return self.render_to_response({"form": form})


class AutheticationUserView(FormView):
    form_class = AuthenticationForm
    success_url = "/"
    template_name = "signin.html"

    def post(self, r: HttpRequest, *args, **kwargs):
        form = self.get_form()
        if form.is_valid():
            login(r, form.get_user())
            return redirect(self.get_success_url())
        return self.render_to_response({"form": form})

    def get(self, r: HttpRequest, *args, **kwargs):
        form = self.get_form()
        return self.render_to_response({"form": form})


class LogoutView(View):
    def post(self, r: HttpRequest, *args, **kwargs):
        if r.user.is_authenticated:
            logout(r)
        return redirect("/")
