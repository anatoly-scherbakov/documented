import pytest
import rich
from rich.console import Console

from documented import Documented
from tests.common import Country


def test_rich(united_states: Country):
    rich.print(united_states)


@pytest.mark.parametrize('level', range(1, 7))
def test_heading_alignment(level):
    class Message(Documented):
        """{self.prefix} **Title**"""

        prefix = '#' * level

    console = Console(width=40, color_system=None)
    with console.capture() as output:
        console.print(Message())

    line = next(row for row in output.get().splitlines() if 'Title' in row)
    # Older Rich versions draw a padded border around level-one headings.
    assert line.startswith(('Title', '┃ Title'))


def test_rich_heading_is_unchanged():
    from rich.markdown import Heading, Markdown

    assert Markdown.elements['heading_open'] is Heading
