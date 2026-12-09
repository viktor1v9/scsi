from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import TemplateView

from ai_agents.agents import BrokerageChatAgent
from ai_agents.context import ENTITY_CONFIG, get_entity_config
from ai_agents.forms import AIAgentSessionForm, ChatMessageForm
from ai_agents.models import AIAgentMessage, AIAgentSession
from ai_agents.tasks import (
    summarize_claim_task,
    summarize_client_task,
    summarize_deal_task,
    summarize_policy_task,
    summarize_proposal_task,
)


TASKS = {
    'client': summarize_client_task,
    'proposal': summarize_proposal_task,
    'policy': summarize_policy_task,
    'claim': summarize_claim_task,
    'deal': summarize_deal_task,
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


class ChatView(LoginRequiredMixin, TemplateView):
    template_name = 'ai_agents/chat.html'

    def get(self, request, session_id=None):
        current_session = self._get_or_create_session(session_id)
        return self.render_to_response(self.get_context_data(current_session=current_session))

    def post(self, request, session_id=None):
        current_session = self._get_or_create_session(session_id)
        form = ChatMessageForm(request.POST)
        if not form.is_valid():
            return self.render_to_response(self.get_context_data(current_session=current_session, form=form))

        with transaction.atomic():
            user_message = AIAgentMessage.objects.create(
                brokerage=request.current_brokerage,
                session=current_session,
                role=AIAgentMessage.Role.USER,
                content_markdown=form.cleaned_data['message'],
            )
            history = self._build_history(current_session)
            answer = BrokerageChatAgent().answer(
                brokerage=request.current_brokerage,
                question=user_message.content_markdown,
                history=history,
            )
            assistant_message = AIAgentMessage.objects.create(
                brokerage=request.current_brokerage,
                session=current_session,
                role=AIAgentMessage.Role.ASSISTANT,
                content_markdown=answer,
            )
            current_session.save(update_fields=['updated_at'])

        return redirect(f'{reverse("ai_chat_session", kwargs={"session_id": current_session.pk})}?stream={assistant_message.pk}')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current_session = kwargs['current_session']
        context['sessions'] = self._sessions()
        context['current_session'] = current_session
        context['conversation_messages'] = current_session.messages.for_brokerage(self.request.current_brokerage)
        context['form'] = kwargs.get('form') or ChatMessageForm()
        context['rename_form'] = AIAgentSessionForm(instance=current_session)
        context['stream_message_id'] = self.request.GET.get('stream')
        return context

    def _sessions(self):
        return AIAgentSession.objects.for_brokerage(self.request.current_brokerage).filter(
            user=self.request.user,
            status=AIAgentSession.Status.ACTIVE,
        )

    def _get_or_create_session(self, session_id):
        if session_id is not None:
            return get_object_or_404(self._sessions(), pk=session_id)
        session = self._sessions().first()
        if session is not None:
            return session
        return AIAgentSession.objects.create(
            brokerage=self.request.current_brokerage,
            user=self.request.user,
            title='Nova conversa',
        )

    def _build_history(self, session):
        rows = session.messages.for_brokerage(self.request.current_brokerage).order_by('-created_at')[:8]
        return '\n'.join(f'{message.get_role_display()}: {message.content_markdown[:500]}' for message in reversed(rows))


class ChatSessionCreateView(LoginRequiredMixin, View):
    def post(self, request):
        session = AIAgentSession.objects.create(
            brokerage=request.current_brokerage,
            user=request.user,
            title='Nova conversa',
        )
        return redirect('ai_chat_session', session_id=session.pk)


class ChatSessionRenameView(LoginRequiredMixin, View):
    def post(self, request, session_id):
        session = get_object_or_404(
            AIAgentSession.objects.for_brokerage(request.current_brokerage),
            pk=session_id,
            user=request.user,
            status=AIAgentSession.Status.ACTIVE,
        )
        form = AIAgentSessionForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            messages.success(request, 'Sessao renomeada com sucesso.')
        else:
            messages.error(request, 'Informe um nome valido para a sessao.')
        return redirect('ai_chat_session', session_id=session.pk)


class ChatSessionArchiveView(LoginRequiredMixin, View):
    def post(self, request, session_id):
        session = get_object_or_404(
            AIAgentSession.objects.for_brokerage(request.current_brokerage),
            pk=session_id,
            user=request.user,
            status=AIAgentSession.Status.ACTIVE,
        )
        session.status = AIAgentSession.Status.ARCHIVED
        session.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Sessao arquivada com sucesso.')
        return redirect('ai_chat')
