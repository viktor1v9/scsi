import csv
import io
from decimal import Decimal

from django.core.files.base import ContentFile
from django.db.models import Sum
from django.urls import reverse
from django.utils import timezone

from claims.models import Claim
from clients.models import Client
from commissions.models import Commission, CommissionSplit
from crm.models import Deal
from notifications.models import Notification
from policies.models import Policy, Renewal
from proposals.models import Proposal
from reports.models import ReportExport


def generate_report_export(export):
    export.status = ReportExport.Status.PROCESSING
    export.error_message = ''
    export.save(update_fields=['status', 'error_message', 'updated_at'])

    try:
        report = build_report(export)
        if export.format == ReportExport.Format.CSV:
            payload, filename, mime_type = render_csv(report)
        else:
            payload, filename, mime_type = render_pdf(export, report)

        export.file.save(filename, ContentFile(payload), save=False)
        export.original_name = filename
        export.mime_type = mime_type
        export.size = len(payload)
        export.row_count = len(report['rows'])
        export.status = ReportExport.Status.COMPLETED
        export.save(update_fields=['file', 'original_name', 'mime_type', 'size', 'row_count', 'status', 'updated_at'])
        create_report_notification(export, Notification.Level.SUCCESS, 'Relatorio pronto', 'Seu relatorio foi gerado com sucesso.')
    except Exception as exc:
        export.status = ReportExport.Status.FAILED
        export.error_message = str(exc)
        export.save(update_fields=['status', 'error_message', 'updated_at'])
        create_report_notification(export, Notification.Level.ERROR, 'Falha ao gerar relatorio', str(exc))
        raise

    return export


def mark_report_export_failed(export, exc):
    export.status = ReportExport.Status.FAILED
    export.error_message = str(exc)
    export.save(update_fields=['status', 'error_message', 'updated_at'])
    create_report_notification(export, Notification.Level.ERROR, 'Falha ao enfileirar relatorio', str(exc))
    return export


def build_report(export):
    builders = {
        ReportExport.ReportType.GENERAL: build_general_report,
        ReportExport.ReportType.PROPOSALS: build_proposals_report,
        ReportExport.ReportType.POLICIES: build_policies_report,
        ReportExport.ReportType.CLAIMS: build_claims_report,
        ReportExport.ReportType.RENEWALS: build_renewals_report,
        ReportExport.ReportType.COMMISSIONS: build_commissions_report,
        ReportExport.ReportType.SPLITS: build_splits_report,
        ReportExport.ReportType.CRM: build_crm_report,
    }
    return builders[export.report_type](export.brokerage, export.filters)


def render_csv(report):
    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')
    writer.writerow(report['headers'])
    writer.writerows(report['rows'])
    payload = output.getvalue().encode('utf-8-sig')
    filename = f'{report["slug"]}-{timezone.now().strftime("%Y%m%d-%H%M%S")}.csv'
    return payload, filename, 'text/csv'


def render_pdf(export, report):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    buffer = io.BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=24, leftMargin=24, topMargin=24, bottomMargin=24)
    styles = getSampleStyleSheet()
    story = [
        Paragraph(report['title'], styles['Title']),
        Paragraph(f'Corretora: {export.brokerage.name}', styles['Normal']),
        Paragraph(format_filters(export.filters), styles['Normal']),
        Spacer(1, 12),
    ]
    table_data = [report['headers']] + (report['rows'] or [['Sem dados'] + [''] * (len(report['headers']) - 1)])
    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3454d1')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#d9dee3')),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 7),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f7fb')]),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 12))
    story.append(Paragraph(f'Gerado em {timezone.localtime().strftime("%d/%m/%Y %H:%M")}', styles['Normal']))
    document.build(story)
    payload = buffer.getvalue()
    filename = f'{report["slug"]}-{timezone.now().strftime("%Y%m%d-%H%M%S")}.pdf'
    return payload, filename, 'application/pdf'


def create_report_notification(export, level, title, message):
    link_url = ''
    if export.status == ReportExport.Status.COMPLETED:
        link_url = reverse('report_download', kwargs={'pk': export.pk})
    Notification.objects.create(
        brokerage=export.brokerage,
        user=export.user,
        title=title,
        message=message,
        level=level,
        link_url=link_url,
    )


def format_filters(filters):
    labels = []
    if filters.get('start_date'):
        labels.append(f'Inicio: {filters["start_date"]}')
    if filters.get('end_date'):
        labels.append(f'Fim: {filters["end_date"]}')
    if filters.get('status'):
        labels.append(f'Status: {filters["status"]}')
    return 'Filtros: ' + (', '.join(labels) if labels else 'nenhum')


def apply_created_filters(queryset, filters, date_field='created_at'):
    if filters.get('start_date'):
        queryset = queryset.filter(**{f'{date_field}__date__gte': filters['start_date']})
    if filters.get('end_date'):
        queryset = queryset.filter(**{f'{date_field}__date__lte': filters['end_date']})
    return queryset


def apply_date_filters(queryset, filters, date_field):
    if filters.get('start_date'):
        queryset = queryset.filter(**{f'{date_field}__gte': filters['start_date']})
    if filters.get('end_date'):
        queryset = queryset.filter(**{f'{date_field}__lte': filters['end_date']})
    return queryset


def apply_status_filter(queryset, filters):
    status = filters.get('status', '').strip()
    if status:
        queryset = queryset.filter(status=status)
    return queryset


def money(value):
    value = value or Decimal('0')
    return f'{value:.2f}'


def build_general_report(brokerage, filters):
    proposals = apply_status_filter(apply_created_filters(Proposal.objects.for_brokerage(brokerage), filters), filters)
    policies = apply_status_filter(apply_created_filters(Policy.objects.for_brokerage(brokerage), filters), filters)
    claims = apply_status_filter(apply_created_filters(Claim.objects.for_brokerage(brokerage), filters, 'opened_at'), filters)
    commissions = apply_status_filter(apply_created_filters(Commission.objects.for_brokerage(brokerage), filters), filters)
    rows = [
        ['Clientes', Client.objects.for_brokerage(brokerage).count(), '-'],
        ['Propostas', proposals.count(), money(proposals.aggregate(total=Sum('premium_amount'))['total'])],
        ['Apolices', policies.count(), money(policies.aggregate(total=Sum('premium_amount'))['total'])],
        ['Sinistros', claims.count(), money(claims.aggregate(total=Sum('estimated_amount'))['total'])],
        ['Comissoes', commissions.count(), money(commissions.aggregate(total=Sum('gross_amount'))['total'])],
    ]
    return {'title': 'Relatorio de gestao geral', 'slug': 'gestao-geral', 'headers': ['Indicador', 'Quantidade', 'Valor'], 'rows': rows}


def build_proposals_report(brokerage, filters):
    queryset = apply_status_filter(apply_created_filters(Proposal.objects.for_brokerage(brokerage), filters), filters)
    queryset = queryset.select_related('client', 'insurer', 'insurance_line').order_by('-created_at')
    rows = [
        [proposal.pk, proposal.created_at.date().isoformat(), proposal.get_status_display(), proposal.client.name, proposal.insurer.name, proposal.insurance_line.name, money(proposal.premium_amount), money(proposal.commission_amount)]
        for proposal in queryset
    ]
    return {'title': 'Relatorio de propostas', 'slug': 'propostas', 'headers': ['ID', 'Data', 'Status', 'Cliente', 'Seguradora', 'Ramo', 'Premio', 'Comissao'], 'rows': rows}


def build_policies_report(brokerage, filters):
    queryset = apply_status_filter(apply_created_filters(Policy.objects.for_brokerage(brokerage), filters), filters)
    queryset = queryset.select_related('client', 'insurer', 'insurance_line').order_by('-created_at')
    rows = [
        [policy.policy_number, policy.get_status_display(), policy.client.name, policy.insurer.name, policy.insurance_line.name, policy.start_date or '', policy.end_date or '', money(policy.premium_amount), money(policy.commission_amount)]
        for policy in queryset
    ]
    return {'title': 'Relatorio de apolices', 'slug': 'apolices', 'headers': ['Apolice', 'Status', 'Cliente', 'Seguradora', 'Ramo', 'Inicio', 'Fim', 'Premio', 'Comissao'], 'rows': rows}


def build_claims_report(brokerage, filters):
    queryset = apply_status_filter(apply_created_filters(Claim.objects.for_brokerage(brokerage), filters, 'opened_at'), filters)
    queryset = queryset.select_related('policy').order_by('-opened_at')
    rows = [
        [claim.claim_number, claim.get_status_display(), claim.policy.policy_number, claim.opened_at.date().isoformat(), claim.event_date or '', money(claim.estimated_amount), money(claim.indemnified_amount)]
        for claim in queryset
    ]
    return {'title': 'Relatorio de sinistros', 'slug': 'sinistros', 'headers': ['Sinistro', 'Status', 'Apolice', 'Abertura', 'Evento', 'Estimado', 'Indenizado'], 'rows': rows}


def build_renewals_report(brokerage, filters):
    queryset = apply_status_filter(apply_date_filters(Renewal.objects.for_brokerage(brokerage), filters, 'due_date'), filters)
    queryset = queryset.select_related('policy', 'new_proposal').order_by('due_date')
    rows = [
        [renewal.policy.policy_number, renewal.get_status_display(), renewal.due_date, renewal.new_proposal_id or '', renewal.notes]
        for renewal in queryset
    ]
    return {'title': 'Relatorio de renovacoes', 'slug': 'renovacoes', 'headers': ['Apolice', 'Status', 'Vencimento', 'Nova proposta', 'Notas'], 'rows': rows}


def build_commissions_report(brokerage, filters):
    queryset = apply_status_filter(apply_created_filters(Commission.objects.for_brokerage(brokerage), filters), filters)
    queryset = queryset.select_related('proposal', 'policy').order_by('-created_at')
    rows = [
        [commission.pk, commission.created_at.date().isoformat(), commission.get_status_display(), commission.proposal_id or '', commission.policy.policy_number if commission.policy else '', money(commission.premium_amount), f'{commission.commission_rate:.2f}%', money(commission.gross_amount), money(commission.brokerage_amount)]
        for commission in queryset
    ]
    return {'title': 'Relatorio de comissoes', 'slug': 'comissoes', 'headers': ['ID', 'Data', 'Status', 'Proposta', 'Apolice', 'Premio', 'Taxa', 'Bruta', 'Retida'], 'rows': rows}


def build_splits_report(brokerage, filters):
    queryset = apply_created_filters(CommissionSplit.objects.for_brokerage(brokerage), filters)
    queryset = queryset.select_related('commission', 'agent', 'producer').order_by('-created_at')
    rows = [
        [split.pk, split.created_at.date().isoformat(), split.commission_id, split.get_recipient_type_display(), split.agent.name if split.agent else '', split.producer.name if split.producer else '', f'{split.rate:.2f}%', money(split.amount)]
        for split in queryset
    ]
    return {'title': 'Relatorio de repasses', 'slug': 'repasses', 'headers': ['ID', 'Data', 'Comissao', 'Tipo', 'Agente', 'Produtor', 'Taxa', 'Valor'], 'rows': rows}


def build_crm_report(brokerage, filters):
    queryset = apply_status_filter(apply_created_filters(Deal.objects.for_brokerage(brokerage), filters), filters)
    queryset = queryset.select_related('client', 'stage', 'stage__pipeline').order_by('stage__position', 'title')
    rows = [
        [deal.pk, deal.title, deal.get_status_display(), deal.client.name, deal.stage.pipeline.name, deal.stage.name, money(deal.value), timezone.localtime(deal.stage_changed_at).strftime('%d/%m/%Y %H:%M')]
        for deal in queryset
    ]
    return {'title': 'Relatorio de CRM e funil', 'slug': 'crm-funil', 'headers': ['ID', 'Titulo', 'Status', 'Cliente', 'Pipeline', 'Etapa', 'Valor', 'Mudanca etapa'], 'rows': rows}
