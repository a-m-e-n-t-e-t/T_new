# User Request — 2026-10-20 03:00:01 UTC

## Topic
Алгоритм обработки сообщения пользователя:
1. Проверить доступ к GitHub (если нет токена — скачать с Яндекс.Диска по ссылке https://disk.yandex.ru/i/3RiKQucdvHI2Sg)
2. Синхронизироваться с GitHub если нужно
3. Обработать запрос пользователя
4. Синхронизироваться с GitHub

## Implementation Required
Pipeline script, reusable for future messages
