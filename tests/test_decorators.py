"""Tests for logging calls with templated docstrings."""
import asyncio
import inspect
import logging
from typing import List

import pytest

from documented.decorators import documented

RUNNING = 'Running'


@documented
def report(  # noqa: WPS451
    customers: List[str],
    /,
    requested_by: str,
    *,
    title: str = 'Report',
) -> List[str]:
    """
    {title} for {requested_by}.

    First customer: {customers[0]}.
    """
    logging.getLogger(__name__).info(RUNNING)
    return customers


def _plain() -> str:
    return RUNNING


def test_call(caplog):
    """Use the signature to bind arguments before calling the function."""
    customers = ['Jo', 'Sam']
    with caplog.at_level(logging.INFO, logger=__name__):
        returned = report(customers, requested_by='Kim')
        report(customers, 'Pat', title='Summary')

    assert returned is customers
    assert report.__name__ == 'report'
    assert report.__doc__ == inspect.unwrap(report).__doc__
    assert caplog.record_tuples == [
        (__name__, logging.INFO, 'Report for Kim.\n\nFirst customer: Jo.'),
        (__name__, logging.INFO, RUNNING),
        (__name__, logging.INFO, 'Summary for Pat.\n\nFirst customer: Jo.'),
        (__name__, logging.INFO, RUNNING),
    ]


def test_disabled_logging(caplog):
    """An unused template must not access arguments."""
    with caplog.at_level(logging.WARNING, logger=__name__):
        assert not report([], 'Kim')
    assert not caplog.records


def test_missing_docstring():
    """Leave functions without docstrings alone, including under -OO."""
    assert documented(_plain) is _plain


def test_render_error(caplog):
    """A broken template must not prevent the call or log the arguments."""
    with caplog.at_level(logging.INFO, logger=__name__):
        assert not report([], 'private')

    assert caplog.messages == [
        'Could not format docstring for report.',
        RUNNING,
    ]


def test_coroutine(caplog):
    """Log when the coroutine runs and propagate its exception."""
    @documented
    async def fetch(name: str) -> None:  # noqa: WPS430
        """Fetch {name}."""
        raise LookupError(name)

    assert inspect.iscoroutinefunction(fetch)
    with caplog.at_level(logging.INFO, logger=__name__):
        request = fetch('orders')
        assert not caplog.records
        with pytest.raises(LookupError, match='orders'):
            asyncio.run(request)

    assert caplog.messages == ['Fetch orders.']
