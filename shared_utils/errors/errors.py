class PayloadNotFound(Exception):
    """Exception raised when payload is empty or does not exist in event input of lambda handler."""

    def __init__(self, message="Payload cannot be found in Lambda event"):
        self.message = message
        super().__init__(self.message)

    def __str__(self):
        return f'{self.message}'

