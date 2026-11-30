"""Rules and eligibility evaluation module for citizen paperwork schemes."""
from .eligibility import load_forms, evaluate, DATA, _OPS

__all__ = ["load_forms", "evaluate", "DATA", "_OPS"]
