"""Excecoes customizadas do AdsPilot."""


class AdsPilotException(Exception):
    """Excecao base do AdsPilot."""

    def __init__(self, message: str = "Erro interno do AdsPilot", status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class NotFoundException(AdsPilotException):
    """Recurso nao encontrado."""

    def __init__(self, message: str = "Recurso nao encontrado"):
        super().__init__(message=message, status_code=404)


class UnauthorizedException(AdsPilotException):
    """Nao autorizado."""

    def __init__(self, message: str = "Nao autorizado"):
        super().__init__(message=message, status_code=401)


class ForbiddenException(AdsPilotException):
    """Acesso proibido."""

    def __init__(self, message: str = "Acesso proibido"):
        super().__init__(message=message, status_code=403)


class ValidationException(AdsPilotException):
    """Erro de validacao."""

    def __init__(self, message: str = "Dados invalidos"):
        super().__init__(message=message, status_code=422)


class MetaAPIException(AdsPilotException):
    """Erro na comunicacao com a Meta Marketing API."""

    def __init__(
        self,
        message: str = "Erro na API do Meta",
        meta_error_code: int | None = None,
        meta_error_subcode: int | None = None,
        meta_error_message: str | None = None,
    ):
        self.meta_error_code = meta_error_code
        self.meta_error_subcode = meta_error_subcode
        self.meta_error_message = meta_error_message
        super().__init__(message=message, status_code=502)


class OpenAIException(AdsPilotException):
    """Erro na comunicacao com a OpenAI API."""

    def __init__(self, message: str = "Erro na API da OpenAI"):
        super().__init__(message=message, status_code=502)


class CampaignPublishException(AdsPilotException):
    """Erro ao publicar campanha no Meta."""

    def __init__(self, message: str = "Erro ao publicar campanha", step: str | None = None):
        self.step = step
        super().__init__(message=message, status_code=500)
