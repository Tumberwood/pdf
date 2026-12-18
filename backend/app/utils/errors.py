class ToolError(Exception):
    """A user-facing processing error with a safe message."""

    def __init__(self, message: str, code: str = "processing_error"):
        super().__init__(message)
        self.message = message
        self.code = code
