from crm.models import Pipeline, PipelineStage


DEFAULT_PIPELINE_STAGES = [
    ('Novo lead', '#0d6efd'),
    ('Contato realizado', '#20c997'),
    ('Cotacao em andamento', '#ffc107'),
    ('Proposta enviada', '#6610f2'),
    ('Negociacao', '#fd7e14'),
    ('Fechado ganho', '#198754'),
    ('Fechado perdido', '#dc3545'),
]


def create_default_pipeline(*, brokerage):
    pipeline = Pipeline.objects.for_brokerage(brokerage).filter(is_default=True).first()
    if pipeline is not None:
        return pipeline

    pipeline, created = Pipeline.objects.get_or_create(
        brokerage=brokerage,
        name='Pipeline padrao',
        defaults={'is_default': True},
    )
    if not pipeline.is_default:
        pipeline.is_default = True
        pipeline.save(update_fields=['is_default', 'updated_at'])
    if created:
        for position, (name, color) in enumerate(DEFAULT_PIPELINE_STAGES, start=1):
            PipelineStage.objects.create(
                brokerage=brokerage,
                pipeline=pipeline,
                name=name,
                color=color,
                position=position,
            )
    return pipeline


def get_default_pipeline(*, brokerage):
    pipeline = Pipeline.objects.for_brokerage(brokerage).filter(is_default=True).first()
    if pipeline is not None:
        return pipeline
    return create_default_pipeline(brokerage=brokerage)
