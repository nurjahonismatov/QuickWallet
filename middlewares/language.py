from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User as TgUser
from pathlib import Path
import json

LOCALES_DIR = Path(__file__).parent.parent / "locales"


class Localization:
    def __init__(self):
        self._data: Dict[str, Dict[str, str]] = {}
        self._load()

    def _load(self):
        for lang in ("uz", "en", "ru"):
            path = LOCALES_DIR / f"{lang}.json"
            if path.exists():
                with open(path, "r", encoding="utf-8") as f:
                    self._data[lang] = json.load(f)

    def get(self, key: str, lang: str = "uz", **kwargs) -> str:
        text = self._data.get(lang, self._data.get("uz", {})).get(key, key)
        if kwargs:
            try:
                return text.format(**kwargs)
            except (KeyError, ValueError):
                return text
        return text


i18n = Localization()


class LanguageMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user: TgUser | None = data.get("event_from_user")
        lang = "uz"
        # Will be overridden by actual user language from DB in handlers if needed
        data["lang"] = lang
        data["t"] = lambda key, **kw: i18n.get(key, lang, **kw)
        return await handler(event, data)
