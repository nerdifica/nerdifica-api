import math

from src.core.exceptions import NerdificaException
from src.financas.schemas import CompoundInterestRequest, CompoundInterestResponse


class ResultTooLargeError(NerdificaException):
    status_code = 422
    detail = "Resultado grande demais para ser calculado"


def calculate_compound_interest(data: CompoundInterestRequest) -> CompoundInterestResponse:
    rate_decimal = data.rate / 100
    try:
        result = data.principal * (1 + rate_decimal) ** data.periods
    except OverflowError as exc:
        raise ResultTooLargeError() from exc
    if not math.isfinite(result):
        raise ResultTooLargeError()
    return CompoundInterestResponse(
        result=round(result, 2),
        interest_earned=round(result - data.principal, 2),
    )
