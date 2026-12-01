# Copyright 2026 Camptocamp SA
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)

try:
    from decorator import decoratorx as decorator
except ImportError:
    from decorator import decorator

from contextlib import contextmanager
from unittest.mock import patch

from ..exceptions import BaseExceptionError


@decorator
def swallow_base_exception_error(func, self):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except BaseExceptionError:
            return None

    return wrapper


@contextmanager
def mock_base_exception_method_env(self, env=None):
    if env is None:
        env = self.env
    with patch(
        "odoo.addons.base_exception.models.base_exception_method.Environment"
    ) as mocked_env:
        mocked_env.return_value = env
        yield


@decorator
def patch_base_exception_method_env(func, self):
    with mock_base_exception_method_env(self):
        return func(self)


@contextmanager
def mock_records_unknown_to_other_env(records):
    """Make ``records`` look like records a second connection cannot see.

    That is the situation of a record created by the very operation that is
    being checked (a delivery order created while confirming a sale order):
    it only exists in the ongoing, not yet committed transaction. A second
    connection cannot be simulated in a test -- it would not even see the
    tables of the test models, which are created in that same transaction --
    so the lookup itself is stubbed out here.
    """
    with patch.object(
        type(records),
        "_get_records_unknown_to",
        lambda self, records_to_check, other_env: records_to_check,
    ):
        yield
