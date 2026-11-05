"""Errors returned to the user as `{kind, error}`."""


class StepError(ValueError):
    kind = "error"


class SqlParseError(StepError):
    kind = "parse"


class NotSelect(StepError):
    kind = "not_select"


class UnsupportedFeature(StepError):
    kind = "unsupported"

    def __init__(self, feature: str) -> None:
        super().__init__(f"Chưa hỗ trợ {feature}.")
        self.feature = feature
