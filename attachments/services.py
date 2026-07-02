from django.contrib.contenttypes.models import ContentType

from attachments.models import Attachment


def get_attachments_for_object(*, brokerage, obj):
    content_type = ContentType.objects.get_for_model(obj, for_concrete_model=False)
    return Attachment.objects.for_brokerage(brokerage).filter(
        content_type=content_type,
        object_id=obj.pk,
    )


def build_attachment_context(*, request, obj, entity_type):
    return {
        'attachments': get_attachments_for_object(
            brokerage=request.current_brokerage,
            obj=obj,
        ),
        'attachment_entity_type': entity_type,
        'attachment_object': obj,
    }
