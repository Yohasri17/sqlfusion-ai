"""The two problems that can stop a question from being answered."""


class CannotAnswerError(Exception):
    """Stop here. The message is safe to show to the user."""


class QueryFailedError(Exception):
    """The SQL has a mistake. The message is for the AI model, so it can try once more."""
