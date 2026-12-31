"""Log a report request using the function's docstring."""
import logging
import sys

from documented.decorators import documented


@documented
def build_report(customers, requested_by):
    """
    Build customers report.

    Requested by {requested_by}.
    """
    return len(customers)


logging.basicConfig(
    level=logging.INFO,
    format='%(message)s',
    stream=sys.stdout,
)
build_report(['Sam', 'Alex'], requested_by='John Doe')
