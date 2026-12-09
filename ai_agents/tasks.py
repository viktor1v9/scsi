from celery import shared_task
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.urls import reverse

from ai_agents.agents import EntitySummaryAgent
from ai_agents.context import get_entity_config
from brokerages.models import Brokerage
from notifications.models import Notification


def summarize_entity(entity_type, brokerage_id, object_id, user_id):
    brokerage = Brokerage.objects.get(pk=brokerage_id, is_active=True)
    user = get_user_model().objects.get(pk=user_id)
    if not user.is_superuser and not user.brokerage_memberships.filter(brokerage=brokerage, is_active=True).exists():
        raise PermissionDenied('Usuario nao pertence a corretora informada.')

    config = get_entity_config(entity_type)
    obj = None
    try:
        queryset = config['model'].objects.for_brokerage(brokerage)
        if config['select_related']:
            queryset = queryset.select_related(*config['select_related'])
        if config['prefetch_related']:
            queryset = queryset.prefetch_related(*config['prefetch_related'])
        obj = queryset.get(pk=object_id)

        context = config['builder'](obj)
        summary = EntitySummaryAgent().summarize(config['label'], context)
        obj.ai_summary = summary
        obj.save(update_fields=['ai_summary', 'updated_at'])

        Notification.objects.create(
            brokerage=brokerage,
            user=user,
            title='Resumo de IA concluido',
            message=f'O resumo de {config["label"]} foi gerado com sucesso.',
            level=Notification.Level.SUCCESS,
            link_url=reverse(config['redirect_name'], kwargs={'pk': obj.pk}),
        )
        return obj.pk
    except Exception as exc:
        link_url = reverse(config['redirect_name'], kwargs={'pk': obj.pk}) if obj is not None else ''
        Notification.objects.create(
            brokerage=brokerage,
            user=user,
            title='Falha ao gerar resumo de IA',
            message=str(exc),
            level=Notification.Level.ERROR,
            link_url=link_url,
        )
        raise


@shared_task(queue='ai')
def summarize_client_task(brokerage_id, client_id, user_id):
    return summarize_entity('client', brokerage_id, client_id, user_id)


@shared_task(queue='ai')
def summarize_proposal_task(brokerage_id, proposal_id, user_id):
    return summarize_entity('proposal', brokerage_id, proposal_id, user_id)


@shared_task(queue='ai')
def summarize_policy_task(brokerage_id, policy_id, user_id):
    return summarize_entity('policy', brokerage_id, policy_id, user_id)


@shared_task(queue='ai')
def summarize_claim_task(brokerage_id, claim_id, user_id):
    return summarize_entity('claim', brokerage_id, claim_id, user_id)


@shared_task(queue='ai')
def summarize_deal_task(brokerage_id, deal_id, user_id):
    return summarize_entity('deal', brokerage_id, deal_id, user_id)
