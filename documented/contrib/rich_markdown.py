from documented.untouchable import Untouchable

try:
    from rich.markdown import Heading, Markdown as RichMarkdown
    from rich.panel import Panel
    from rich.text import Text
except ImportError:  # pragma: nocover
    from documented import DocumentedError  # noqa: WPS433

    class RichNotInstalled(DocumentedError):
        """
        The `rich` library is not installed.

        There was an attempt to visualize a `Documented` object as Markdown via
        `rich` library, but that one is not installed. Perhaps you would want
        to do:

        ```
        pip install rich
        ```
        """

    Markdown = Untouchable(  # type: ignore   # noqa: WPS440
        exception=RichNotInstalled(),
    )
else:
    class _LeftHeading(Heading):
        """Keep Rich's heading styling and align the title with the body."""

        def __rich_console__(self, console, options):
            for item in super().__rich_console__(console, options):
                # Rich 13 and 14 wrap the first heading in a panel.
                title = item.renderable if isinstance(item, Panel) else item
                if isinstance(title, Text):
                    title.justify = 'left'
                yield item

    class Markdown(RichMarkdown):
        """Use left-aligned headings only for Documented objects."""

        elements = {**RichMarkdown.elements, 'heading_open': _LeftHeading}
