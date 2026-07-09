from typing import TypedDict

from django.conf import settings
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph


class SummaryState(TypedDict):
    entity_label: str
    context: str
    summary: str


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
