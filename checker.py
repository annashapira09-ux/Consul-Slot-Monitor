import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class SlotResult:
    consulate: str
    available: bool
    message: str


async def check_uk() -> SlotResult:
    # TODO: реализовать парсинг VFS Global (UK)
    # URL: https://visa.vfsglobal.com/rus/ru/gbr
    # Учитывай: Cloudflare, reCAPTCHA, авторизация.
    # Скорее всего понадобится playwright + ротация прокси.
    logger.info("UK checker: not implemented yet")
    return SlotResult(consulate="uk", available=False, message="Чекер UK пока не реализован")


async def check_ch() -> SlotResult:
    # TODO: реализовать парсинг TLScontact (Switzerland)
    # URL: https://visas-ru.tlscontact.com/
    # Аналогично UK: антибот защита, авторизация.
    logger.info("CH checker: not implemented yet")
    return SlotResult(consulate="ch", available=False, message="Чекер CH пока не реализован")


CHECKERS = {
    "uk": check_uk,
    "ch": check_ch,
}
