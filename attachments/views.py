from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import PermissionDenied
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect
from django.views import View

from attachments.forms import AttachmentUploadForm
from attachments.models import Attachment
from claims.models import Claim
from clients.models import Client
from policies.models import Policy
from proposals.models import Proposal


ENTITY_CONFIG = {
    'client': (Client, 'client_detail'),
    'proposal': (Proposal, 'proposal_detail'),
    'policy': (Policy, 'policy_detail'),
    'claim': (Claim, 'claim_detail'),
}


class AttachmentUploadView(LoginRequiredMixin, View):
    def post(self, request, entity_type, object_id):
        model, redirect_name = self._get_entity_config(entity_type)
        obj = get_object_or_404(model.objects.for_brokerage(request.current_brokerage), pk=object_id)
        form = AttachmentUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            messages.error(request, '; '.join(form.errors['file']))
            return redirect(redirect_name, pk=obj.pk)

        uploaded_file = form.cleaned_data['file']
        Attachment.objects.create(
            brokerage=request.current_brokerage,
            content_type=ContentType.objects.get_for_model(obj, for_concrete_model=False),
            object_id=obj.pk,
            file=uploaded_file,
            original_name=uploaded_file.name,
            mime_type=getattr(uploaded_file, 'content_type', '') or '',
            size=uploaded_file.size,
            uploaded_by=request.user,
        )
        messages.success(request, 'Anexo enviado com sucesso.')
        return redirect(redirect_name, pk=obj.pk)

    def _get_entity_config(self, entity_type):
        if entity_type not in ENTITY_CONFIG:
            raise PermissionDenied('Tipo de entidade nao permitido para anexos.')
        return ENTITY_CONFIG[entity_type]


class AttachmentDownloadView(LoginRequiredMixin, View):
    def get(self, request, pk):
        attachment = get_object_or_404(
            Attachment.objects.for_brokerage(request.current_brokerage),
            pk=pk,
        )
        content_object = attachment.content_object
        if content_object is None or content_object.brokerage_id != request.current_brokerage.id:
            raise PermissionDenied('Anexo nao autorizado para a corretora atual.')

        return FileResponse(
            attachment.file.open('rb'),
            as_attachment=True,
            filename=attachment.original_name,
            content_type=attachment.mime_type or 'application/octet-stream',
        )
