"""Native diagnostics retain their historical text for the aggregate verifier."""
class Diagnostic(str):
    def __new__(cls, message, path=None, finding=False):
        obj = super().__new__(cls, message)
        obj.path, obj.finding = path, finding
        return obj


def below(prefix, errors):
    return [Diagnostic(e, prefix + e.path if getattr(e, "path", None) is not None else None,
                       getattr(e, "finding", False)) for e in errors]
