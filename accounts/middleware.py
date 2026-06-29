from django.conf import settings
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied

from accounts.models import BrokerageMembership


class CurrentTenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.current_brokerage = None
        request.current_membership = None

        if self._is_public_path(request.path_info):
            return self.get_response(request)

        if request.path_info.startswith('/admin/') and not request.user.is_authenticated:
            return self.get_response(request)

        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), settings.LOGIN_URL)

        if request.user.is_superuser:
            return self.get_response(request)

        membership = (
            BrokerageMembership.objects.select_related('brokerage')
            .filter(user=request.user, is_active=True, brokerage__is_active=True)
            .order_by('created_at')
            .first()
        )
        if membership is None:
            raise PermissionDenied('Usuario sem vinculo ativo com uma corretora.')

        request.current_membership = membership
        request.current_brokerage = membership.brokerage
        return self.get_response(request)

    def _is_public_path(self, path):
        public_paths = getattr(settings, 'PUBLIC_PATHS', [])
        if path in public_paths:
            return True

        public_prefixes = getattr(settings, 'PUBLIC_PATH_PREFIXES', [])
        return any(path.startswith(prefix) for prefix in public_prefixes)
