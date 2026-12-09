"""Патч совместимости BaseContext.__copy__ для Django < 5.2.8 на Python 3.14+."""

from copy import copy
import sys
import django


def patch_base_context_for_py314() -> None:
    """Исправляет BaseContext.__copy__ (Django #35844) при работе на Python 3.14+."""
    if sys.version_info < (3, 14) or django.VERSION >= (5, 2, 8):
        return

    from django.template.context import BaseContext

    if getattr(BaseContext.__copy__, "_py314_patched", False):
        return

    def _safe_base_context_copy(self: BaseContext) -> BaseContext:
        duplicate = BaseContext()
        duplicate.__class__ = self.__class__
        duplicate.__dict__ = copy(self.__dict__)
        duplicate.dicts = self.dicts[:]
        return duplicate

    _safe_base_context_copy._py314_patched = True  # type: ignore[attr-defined]
    BaseContext.__copy__ = _safe_base_context_copy  # type: ignore[method-assign]
