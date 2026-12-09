from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from langchain_core.messages import AIMessage

from accounts.models import BrokerageMembership
from ai_agents.models import AIAgentMessage, AIAgentSession
from ai_agents.tasks import summarize_client_task
from brokerages.models import Brokerage
from claims.models import Claim
from clients.models import Client
from commissions.models import Commission
from core.celery import app as celery_app
from crm.models import Deal, Pipeline, PipelineStage
from insurance_lines.models import InsuranceLine
from insurers.models import Insurer
from notifications.models import Notification
from policies.models import Policy, PolicyCoveredItem, Renewal
from proposals.models import Proposal, ProposalCoveredItem


@override_settings(OPENAI_API_KEY='test-key')
class TenantAIAcceptanceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.brokerage = Brokerage.objects.create(name='Corretora Norte', slug='norte')
        cls.other_brokerage = Brokerage.objects.create(name='Corretora Sul', slug='sul')
        user_model = get_user_model()
        cls.user = user_model.objects.create_user(email='norte@example.test')
        cls.coworker = user_model.objects.create_user(email='operador@example.test')
        cls.other_user = user_model.objects.create_user(email='sul@example.test')
        BrokerageMembership.objects.bulk_create([
            BrokerageMembership(brokerage=cls.brokerage, user=cls.user, role='owner'),
            BrokerageMembership(brokerage=cls.brokerage, user=cls.coworker, role='operator'),
            BrokerageMembership(brokerage=cls.other_brokerage, user=cls.other_user, role='owner'),
        ])
        cls.insured = Client.objects.create(
            brokerage=cls.brokerage, name='Horizonte Norte', document='100', type=Client.ClientType.COMPANY,
        )
        cls.other_insured = Client.objects.create(
            brokerage=cls.other_brokerage, name='Horizonte Sul', document='100', type=Client.ClientType.COMPANY,
        )
        cls.deal = cls.create_deal(cls.insured, 'Renovação Norte', 'Análise Norte')
        cls.other_deal = cls.create_deal(cls.other_insured, 'Renovação Sul', 'Análise Sul')
        cls.proposal, cls.policy, cls.claim = cls.create_insurance_data(cls.insured, 'Norte', 27)
        cls.foreign_proposal, cls.foreign_policy, cls.foreign_claim = cls.create_insurance_data(cls.other_insured, 'Sul', 560)

    @classmethod
    def create_deal(cls, insured, title, stage_name):
        pipeline = Pipeline.objects.create(brokerage=insured.brokerage, name='Comercial')
        stage = PipelineStage.objects.create(brokerage=insured.brokerage, pipeline=pipeline, name=stage_name)
        return Deal.objects.create(brokerage=insured.brokerage, client=insured, stage=stage, title=title)

    @classmethod
    def create_insurance_data(cls, insured, region, commission):
        brokerage = insured.brokerage
        insurer = Insurer.objects.create(brokerage=brokerage, name=f'Seguradora {region}', cnpj='100')
        line = InsuranceLine.objects.create(brokerage=brokerage, name='Patrimonial')
        proposal = Proposal.objects.create(brokerage=brokerage, client=insured, insurer=insurer, insurance_line=line)
        proposal_item = ProposalCoveredItem.objects.create(
            brokerage=brokerage, proposal=proposal, item_type=ProposalCoveredItem.ItemType.PROPERTY,
            description=f'Imóvel {region}',
        )
        policy = Policy.objects.create(
            brokerage=brokerage, proposal=proposal, client=insured, insurer=insurer, insurance_line=line,
            policy_number=f'AP-{region}',
        )
        policy_item = PolicyCoveredItem.objects.create(
            brokerage=brokerage, policy=policy, source_proposal_item=proposal_item,
            item_type=proposal_item.item_type, description=proposal_item.description,
        )
        claim = Claim.objects.create(
            brokerage=brokerage, policy=policy, covered_item=policy_item,
            claim_number=f'SIN-{region}', description=f'Evento {region}',
        )
        Renewal.objects.create(brokerage=brokerage, policy=policy, due_date=timezone.localdate())
        Commission.objects.create(brokerage=brokerage, policy=policy, premium_amount=commission * 10, commission_rate=10)
        return proposal, policy, claim

    def setUp(self):
        self.client.force_login(self.user)
        eager_settings = {'task_always_eager': True, 'task_eager_propagates': True, 'broker_url': 'memory://'}
        self.addCleanup(celery_app.conf.update, {key: celery_app.conf[key] for key in eager_settings})
        celery_app.conf.update(eager_settings)
        model = patch('ai_agents.agents.ChatOpenAI', autospec=True)
        self.model = model.start().return_value
        self.addCleanup(model.stop)

    def test_client_summary_persists_markdown_and_notifies_requester(self):
        self.model.invoke.return_value = AIMessage(content='## Resumo\n\nCliente **ativo**.')
        detail_url = reverse('client_detail', args=[self.insured.pk])
        request_url = reverse('ai_entity_summary', args=['client', self.insured.pk])

        self.assertIn(request_url, self.client.get(detail_url).content.decode())
        self.assertRedirects(self.client.post(request_url), detail_url)

        self.insured.refresh_from_db()
        self.assertEqual(self.insured.ai_summary, '## Resumo\n\nCliente **ativo**.')
        prompt = self.model.invoke.call_args.args[0][-1].content
        self.assertIn('Nome: Horizonte Norte', prompt)
        self.assertNotIn('Horizonte Sul', prompt)
        notification = Notification.objects.get(brokerage=self.brokerage, user=self.user)
        self.assertEqual(notification.level, Notification.Level.SUCCESS)
        self.assertEqual(notification.link_url, detail_url)
        self.assertEqual(self.client.get(reverse('notification_api')).json()['unread_count'], 1)
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(notification.get_open_url()).status_code, 404)

    def test_summary_rejects_foreign_client_and_foreign_task_requester(self):
        request_url = reverse('ai_entity_summary', args=['client', self.other_insured.pk])

        self.assertEqual(self.client.post(request_url, {'brokerage_id': self.other_brokerage.pk}).status_code, 404)
        with self.assertRaises(Client.DoesNotExist):
            summarize_client_task.delay(self.brokerage.pk, self.other_insured.pk, self.user.pk)
        with self.assertRaises(PermissionDenied):
            summarize_client_task.delay(self.other_brokerage.pk, self.other_insured.pk, self.user.pk)

        self.other_insured.refresh_from_db()
        self.assertEqual(self.other_insured.ai_summary, '')
        self.assertFalse(Notification.objects.filter(level=Notification.Level.SUCCESS).exists())
        self.model.invoke.assert_not_called()

    def test_deal_summary_is_available_and_uses_current_tenant(self):
        self.model.invoke.return_value = AIMessage(content='## Resumo da negociação')
        detail_url = reverse('deal_detail', args=[self.deal.pk])
        request_url = reverse('ai_entity_summary', args=['deal', self.deal.pk])
        other_request_url = reverse('ai_entity_summary', args=['deal', self.other_deal.pk])

        self.assertIn(request_url, self.client.get(detail_url).content.decode())
        self.assertEqual(self.client.post(other_request_url).status_code, 404)
        self.assertRedirects(self.client.post(request_url), detail_url)

        self.deal.refresh_from_db()
        self.assertEqual(self.deal.ai_summary, '## Resumo da negociação')
        prompt = self.model.invoke.call_args.args[0][-1].content
        self.assertIn('Renovação Norte', prompt)
        self.assertIn('Análise Norte', prompt)
        self.assertNotIn('Análise Sul', prompt)
        self.assertTrue(Notification.objects.filter(brokerage=self.brokerage, user=self.user, link_url=detail_url).exists())

    def test_proposal_policy_and_claim_summaries_respect_tenant(self):
        self.model.invoke.return_value = AIMessage(content='## Resumo gerado')
        for kind, entity, foreign, expected_context in [
            ('proposal', self.proposal, self.foreign_proposal, 'Imóvel Norte'),
            ('policy', self.policy, self.foreign_policy, 'AP-Norte'),
            ('claim', self.claim, self.foreign_claim, 'Evento Norte'),
        ]:
            with self.subTest(entity=kind):
                detail_url = reverse(f'{kind}_detail', args=[entity.pk])
                request_url = reverse('ai_entity_summary', args=[kind, entity.pk])
                self.assertIn(request_url, self.client.get(detail_url).content.decode())
                self.assertRedirects(self.client.post(request_url), detail_url)
                entity.refresh_from_db()
                self.assertEqual(entity.ai_summary, '## Resumo gerado')
                prompt = self.model.invoke.call_args.args[0][-1].content
                self.assertIn(expected_context, prompt)
                self.assertNotIn('Sul', prompt)
                self.assertTrue(Notification.objects.filter(brokerage=self.brokerage, user=self.user, link_url=detail_url).exists())

                foreign_url = reverse('ai_entity_summary', args=[kind, foreign.pk])
                self.assertEqual(self.client.post(foreign_url).status_code, 404)
                foreign.refresh_from_db()
                self.assertEqual(foreign.ai_summary, '')

    def test_chat_uses_authenticated_tenant_for_tools_and_renders_markdown(self):
        session_url = self.client.post(reverse('ai_chat_create')).url
        conversation = AIAgentSession.objects.get(brokerage=self.brokerage, user=self.user)
        AIAgentMessage.objects.create(
            brokerage=self.brokerage, session=conversation, role=AIAgentMessage.Role.USER,
            content_markdown='Histórico da corretora Norte',
        )
        self.model.invoke.side_effect = [
            AIMessage(content='## Cliente\n\n**Horizonte Norte**'),
            AIMessage(content='A informação solicitada não foi encontrada na corretora atual.'),
        ]

        response = self.client.post(session_url, {'message': 'Horizonte', 'brokerage_id': self.other_brokerage.pk})
        stored = AIAgentMessage.objects.get(session=conversation, role=AIAgentMessage.Role.ASSISTANT)
        self.assertEqual(stored.brokerage, self.brokerage)
        self.assertEqual(stored.content_markdown, '## Cliente\n\n**Horizonte Norte**')
        self.assertRedirects(response, f'{session_url}?stream={stored.pk}')
        response = self.client.get(response.url)
        self.assertContains(response, '<h2>Cliente</h2>')
        self.assertContains(response, '<strong>Horizonte Norte</strong>')
        self.assertContains(response, 'stream-message')
        prompt = self.model.invoke.call_args.args[0][-1].content
        self.assertIn('Histórico da corretora Norte', prompt)
        self.assertIn('Clientes encontrados: Horizonte Norte (Ativo)', prompt)
        self.assertIn('Seguradora Norte', prompt)
        self.assertIn('Apolices recentes: AP-Norte', prompt)
        self.assertIn('Sinistros recentes: SIN-Norte', prompt)
        self.assertIn('Renovacoes proximas: AP-Norte', prompt)
        self.assertRegex(prompt, r'Comissoes: bruta 27(?:\.0+)?,')
        self.assertIn('Funil CRM: Análise Norte: 1', prompt)
        self.assertNotIn('Sul', prompt)

        self.assertEqual(self.client.post(session_url, {'message': 'Horizonte Sul'}).status_code, 302)
        prompt = self.model.invoke.call_args.args[0][-1].content
        self.assertIn('Clientes encontrados: nenhum', prompt)
        self.assertNotIn('Horizonte Sul (Ativo)', prompt)
        self.assertContains(
            self.client.get(session_url), 'A informação solicitada não foi encontrada na corretora atual.',
        )

    def test_chat_sessions_are_private_by_tenant_and_user(self):
        for brokerage, user in [(self.other_brokerage, self.other_user), (self.brokerage, self.coworker)]:
            conversation = AIAgentSession.objects.create(brokerage=brokerage, user=user, title='Conversa reservada')
            path = reverse('ai_chat_session', args=[conversation.pk])
            with self.subTest(user=user.email):
                self.assertEqual(self.client.get(path).status_code, 404)
                self.assertEqual(self.client.post(path, {'message': 'Mensagem'}).status_code, 404)
                self.assertEqual(self.client.post(reverse('ai_chat_rename', args=[conversation.pk]), {'title': 'Novo'}).status_code, 404)
                self.assertEqual(self.client.post(reverse('ai_chat_archive', args=[conversation.pk])).status_code, 404)
                conversation.refresh_from_db()
                self.assertEqual(conversation.title, 'Conversa reservada')
                self.assertEqual(conversation.status, AIAgentSession.Status.ACTIVE)
        self.assertNotContains(self.client.get(reverse('ai_chat')), 'Conversa reservada')
        self.model.invoke.assert_not_called()

    def test_foreign_message_is_excluded_from_chat_history_and_template(self):
        conversation = AIAgentSession.objects.create(brokerage=self.brokerage, user=self.user)
        session_url = reverse('ai_chat_session', args=[conversation.pk])
        AIAgentMessage.objects.create(
            brokerage=self.other_brokerage, session=conversation, role=AIAgentMessage.Role.ASSISTANT,
            content_markdown='Mensagem de outra corretora',
        )
        self.model.invoke.return_value = AIMessage(content='## Resposta')

        self.assertNotIn('Mensagem de outra corretora', self.client.get(session_url).content.decode())
        self.assertEqual(self.client.post(session_url, {'message': 'Horizonte'}).status_code, 302)
        prompt = self.model.invoke.call_args.args[0][-1].content
        self.assertNotIn('Mensagem de outra corretora', prompt)

    def test_chat_markdown_does_not_activate_raw_html_or_unsafe_urls(self):
        session_url = self.client.post(reverse('ai_chat_create')).url
        self.model.invoke.return_value = AIMessage(content=(
            '## Dados\n\n'
            '<span class="modelo-externo">Texto do modelo</span>\n\n'
            '[Consulta](https://example.test) e [URL bloqueada](javascript:blocked)'
        ))

        response = self.client.post(session_url, {'message': 'Horizonte'}, follow=True)

        self.assertContains(response, '<h2>Dados</h2>')
        self.assertContains(response, '<a href="https://example.test">Consulta</a>')
        self.assertContains(response, 'URL bloqueada')
        html = response.content.decode()
        self.assertNotIn('<span class="modelo-externo">', html)
        self.assertNotIn('href="javascript:blocked"', html)
