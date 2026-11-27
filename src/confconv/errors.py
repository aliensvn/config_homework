"""Исключения транслятора учебного конфигурационного языка."""


class ConfigError(Exception):
    """Базовая ошибка обработки конфигурации."""


class ConfigSyntaxError(ConfigError):
    """Синтаксическая ошибка во входном тексте."""


class ConfigEvalError(ConfigError):
    """Ошибка вычисления констант на этапе трансляции."""
