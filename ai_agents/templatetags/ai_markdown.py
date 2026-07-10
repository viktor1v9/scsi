import markdown
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def markdown_to_html(value):
    html = markdown.markdown(
        value or '',
        extensions=['extra', 'sane_lists'],
        output_format='html',
    )
    return mark_safe(html)
