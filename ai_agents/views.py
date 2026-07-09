from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.views import View

from ai_agents.context import ENTITY_CONFIG, get_entity_config
from ai_agents.tasks import (
    summarize_claim_task,
    summarize_client_task,
    summarize_policy_task,
    summarize_proposal_task,
)


TASKS = {
    'client': summarize_client_task,
    'proposal': summarize_proposal_task,
    'policy': summarize_policy_task,
    'claim': summarize_claim_task,
}


class EntitySummaryRequestView(LoginRequiredMixin, View):
    def post(self, request, entity_type, pk):
        if entity_type not in ENTITY_CONFIG:
            raise PermissionDenied('Tipo de entidade nao permitido para resumo.')

        config = get_entity_config(entity_type)
        obj = get_object_or_404(config['model'].objects.for_brokerage(request.current_brokerage), pk=pk)
        try:
            TASKS[entity_type].delay(request.current_brokerage.pk, obj.pk, request.user.pk)
            messages.success(request, 'Resumo solicitado com sucesso. Voce sera notificado ao finalizar.')
        except Exception as exc:
            messages.error(request, f'Nao foi possivel solicitar o resumo: {exc}')
        return redirect(config['redirect_name'], pk=obj.pk)
