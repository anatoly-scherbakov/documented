"""Turn templated function docstrings into log messages."""
import inspect
import logging
from functools import wraps
from typing import Awaitable, TypeVar, cast

Function = TypeVar('Function')


def _log_call(
    logger: logging.Logger,
    name: str,
    template: str,
    bound: inspect.BoundArguments,
) -> None:
    bound.apply_defaults()
    try:
        message = template.format(**bound.arguments)
    except Exception:
        # Formatting can run user code, including property getters.
        logger.warning('Could not format docstring for %s.', name)
    else:
        logger.info(message)


def documented(function: Function) -> Function:
    """
    Log the docstring with the call's arguments before running the function.

    Args:
        function: Function with a docstring containing named format fields.

    Returns:
        A callable with the same signature as the original function.
    """
    if not callable(function) or not function.__doc__:
        return function

    call = function
    template = inspect.cleandoc(function.__doc__)
    signature = inspect.signature(function)
    logger = logging.getLogger(function.__module__)

    @wraps(function)
    def wrapped(*args: object, **kwargs: object) -> object:  # noqa: WPS430
        if logger.isEnabledFor(logging.INFO):
            _log_call(
                logger,
                wrapped.__qualname__,
                template,
                signature.bind(*args, **kwargs),
            )

        return call(*args, **kwargs)

    if inspect.iscoroutinefunction(function):
        @wraps(function)
        async def coroutine(*args: object, **kwargs: object):  # noqa: WPS430
            return await cast(Awaitable[object], wrapped(*args, **kwargs))
        return cast(Function, coroutine)

    return cast(Function, wrapped)
