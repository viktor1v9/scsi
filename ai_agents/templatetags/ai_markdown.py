from html import unescape
from urllib.parse import urlsplit

import markdown
from django import template
from django.utils.safestring import mark_safe
from markdown.treeprocessors import Treeprocessor

register = template.Library()


def safe_url(value):
    # Check the scheme after decoding HTML entities and skipping ASCII whitespace and controls.
    normalized = ''.join(char for char in unescape(value) if ord(char) > 32)
    try:
        return urlsplit(normalized).scheme in {'', 'http', 'https', 'mailto'}
    except ValueError:
        return False


class SafeMarkdownLinks(Treeprocessor):
    def run(self, root):
        for tag, attribute in [('a', 'href'), ('img', 'src')]:
            for element in root.iter(tag):
                if attribute in element.attrib and not safe_url(element.get(attribute)):
                    del element.attrib[attribute]


@register.filter
def markdown_to_html(value):
    renderer = markdown.Markdown(
        extensions=['fenced_code', 'footnotes', 'def_list', 'tables', 'abbr', 'sane_lists'],
        output_format='html',
    )
    renderer.preprocessors.deregister('html_block')
    renderer.inlinePatterns.deregister('html')
    renderer.treeprocessors.register(SafeMarkdownLinks(renderer), 'safe_links', -10)
    return mark_safe(renderer.convert(value or ''))
