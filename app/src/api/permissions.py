from rest_framework import permissions

from .models import APIClient


class HasValidClientPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        client_id, client_secret = self._extract_credentials(request)

        if not client_id or not client_secret:
            return False

        try:
            APIClient.objects.get(
                client_id=client_id,
                client_secret=client_secret,
            )
            return True
        except APIClient.DoesNotExist:
            return False

    def _extract_credentials(self, request):
        client_id = request.headers.get('X-Client-ID')
        client_secret = request.headers.get('X-Client-Secret')
        return client_id, client_secret
