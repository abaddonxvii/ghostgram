# Ghostgram · вход для нового ИИ

Неофициальный клиент Telegram для iOS. Раздел дополнительных настроек, логика функций и интеграция с основным приложением разделены по модулям.

**Стек** · iOS · Swift · Bazel · Xcode

Сначала сверь [правила](../../AGENTS.md), ветку и SHA. Затем прочти [итог](AI_SESSION_HANDOFF.md), [решения](AI_MEMORY.md) и [открытый вопрос](AI_CURRENT_TASKS.md). Если доступен только GitHub, укажи это в отчёте. [Один запрос для копирования](AI_BOOTSTRAP_PROMPT.md).

## Где искать

- [CLAUDE.md](../../CLAUDE.md) — Руководство сборки и ограничения подсистем.
- [build-system/Make/Make.py](../../build-system/Make/Make.py) — Обёртка Bazel.
- [Ghostgram/Features/Sources/GGFeatures.swift](../../Ghostgram/Features/Sources/GGFeatures.swift) — Регистрация функций.
- [Ghostgram/GGCore](../../Ghostgram/GGCore) — Основная логика.
- [Ghostgram/GGSettingsUI/Sources/GGSettingsUI.swift](../../Ghostgram/GGSettingsUI/Sources/GGSettingsUI.swift) — Интерфейс настроек.
- [Ghostgram/Strings](../../Ghostgram/Strings) — Локализация.
- [Tests/ComposerHarness](../../Tests/ComposerHarness) — Изолированное окружение редактора.
- [docs/ui-testing.md](../../docs/ui-testing.md) — Проверки на симуляторе.

## Границы

Не запускай сборку, подпись, внешние действия CI или рассылку без отдельного поручения. Не используй чужие ключи и данные аккаунтов.

[Порядок проверок](AI_WORKFLOWS.md) · [Машиночитаемый снимок](PROJECT_CONTEXT.json)

[Сценарий проверки и передача результата](AI_CONTINUATION.md)
