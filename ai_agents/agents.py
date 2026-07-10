from typing import TypedDict

from django.conf import settings
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph

from ai_agents.tools import build_chat_tool_context


class SummaryState(TypedDict):
    entity_label: str
    context: str
    summary: str


class ChatState(TypedDict):
    question: str
    tenant_context: str
    history: str
    answer: str


class EntitySummaryAgent:
    def __init__(self):
        self.graph = self._build_graph()

    def summarize(self, entity_label, context):
        result = self.graph.invoke({'entity_label': entity_label, 'context': context, 'summary': ''})
        return result['summary']

    def _build_graph(self):
        graph = StateGraph(SummaryState)
        graph.add_node('generate_summary', self._generate_summary)
        graph.set_entry_point('generate_summary')
        graph.add_edge('generate_summary', END)
        return graph.compile()

    def _generate_summary(self, state):
        if not settings.OPENAI_API_KEY:
            return {'summary': self._fallback_summary(state['entity_label'], state['context'])}

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    'system',
                    'Voce e um assistente operacional de uma corretora de seguros. '
                    'Gere um resumo curto em Markdown, sem inventar dados e sem expor IDs internos desnecessarios.',
                ),
                (
                    'human',
                    'Entidade: {entity_label}\n\nContexto filtrado por tenant:\n{context}\n\n'
                    'Retorne: situacao atual, pontos de atencao e proximas acoes recomendadas.',
                ),
            ]
        )
        model = ChatOpenAI(model=settings.OPENAI_MODEL, temperature=0.2, api_key=settings.OPENAI_API_KEY)
        response = model.invoke(prompt.format_messages(entity_label=state['entity_label'], context=state['context']))
        return {'summary': response.content}

    def _fallback_summary(self, entity_label, context):
        return (
            f'## Resumo de {entity_label}\n\n'
            'A chave `OPENAI_API_KEY` nao esta configurada, entao foi gerado um resumo operacional local.\n\n'
            '### Dados considerados\n'
            f'{context}\n\n'
            '### Proximas acoes\n'
            '- Revisar os dados principais da entidade.\n'
            '- Complementar informacoes ausentes antes de tomar decisoes operacionais.'
        )


class BrokerageChatAgent:
    def __init__(self):
        self.graph = self._build_graph()

    def answer(self, brokerage, question, history=''):
        tenant_context = build_chat_tool_context(brokerage, question)
        result = self.graph.invoke(
            {
                'question': question,
                'tenant_context': tenant_context,
                'history': history,
                'answer': '',
            }
        )
        return result['answer']

    def _build_graph(self):
        graph = StateGraph(ChatState)
        graph.add_node('generate_answer', self._generate_answer)
        graph.set_entry_point('generate_answer')
        graph.add_edge('generate_answer', END)
        return graph.compile()

    def _generate_answer(self, state):
        if not settings.OPENAI_API_KEY:
            return {'answer': self._fallback_answer(state)}

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    'system',
                    'Voce e um agente de IA operacional para uma corretora de seguros. '
                    'Responda em Markdown, use apenas o contexto do tenant fornecido, nao invente dados, '
                    'e diga explicitamente quando a informacao nao estiver disponivel.',
                ),
                (
                    'human',
                    'Historico recente:\n{history}\n\nDados do tenant:\n{tenant_context}\n\nPergunta do usuario:\n{question}',
                ),
            ]
        )
        model = ChatOpenAI(model=settings.OPENAI_MODEL, temperature=0.2, api_key=settings.OPENAI_API_KEY)
        response = model.invoke(
            prompt.format_messages(
                history=state['history'],
                tenant_context=state['tenant_context'],
                question=state['question'],
            )
        )
        return {'answer': response.content}

    def _fallback_answer(self, state):
        return (
            '## Resposta operacional\n\n'
            'A chave `OPENAI_API_KEY` nao esta configurada, entao esta resposta foi gerada localmente com base nas tools tenant-safe.\n\n'
            '### Dados encontrados\n'
            f'{state["tenant_context"]}\n\n'
            '### Orientacao\n'
            '- Use os resultados acima como base operacional inicial.\n'
            '- Se precisar de uma consulta especifica, informe cliente, apolice, proposta ou status desejado.'
        )
