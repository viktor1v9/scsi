from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from policies.models import Policy, PolicyCoveredItem
from proposals.models import Proposal


@transaction.atomic
def generate_policy_from_proposal(*, brokerage, proposal, user):
    proposal = (
        Proposal.objects.select_for_update()
        .select_related('client', 'insurer', 'insurance_line')
        .prefetch_related('covered_items')
        .get(pk=proposal.pk)
    )

    if proposal.brokerage_id != brokerage.id:
        raise PermissionDenied('Proposta nao pertence a corretora atual.')
    if not user.is_authenticated:
        raise PermissionDenied('Usuario nao autenticado.')
    if Policy.objects.filter(brokerage=brokerage, proposal=proposal).exists():
        raise ValidationError('Esta proposta ja possui uma apolice gerada.')
    if proposal.status != Proposal.Status.APPROVED:
        raise ValidationError('Apenas propostas aprovadas podem gerar apolices.')

    policy = Policy(
        brokerage=brokerage,
        proposal=proposal,
        client=proposal.client,
        insurer=proposal.insurer,
        insurance_line=proposal.insurance_line,
        policy_number=_build_policy_number(proposal),
        status=Policy.Status.ACTIVE,
        start_date=proposal.proposed_start_date,
        end_date=proposal.proposed_end_date,
        premium_amount=proposal.premium_amount,
        commission_amount=proposal.commission_amount,
        ai_summary=proposal.ai_summary,
    )
    policy.full_clean()
    policy.save()

    for proposal_item in proposal.covered_items.all():
        policy_item = PolicyCoveredItem(
            brokerage=brokerage,
            policy=policy,
            source_proposal_item=proposal_item,
            item_type=proposal_item.item_type,
            description=proposal_item.description,
            metadata=proposal_item.metadata,
        )
        policy_item.full_clean()
        policy_item.save()

    proposal.status = Proposal.Status.CONVERTED
    proposal.save(update_fields=['status', 'updated_at'])
    return policy


def _build_policy_number(proposal):
    return f'SCSI-{proposal.brokerage_id:04d}-{proposal.pk:06d}'
