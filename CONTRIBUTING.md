# Участие в разработке / Contributing

Спасибо за интерес к русской локализации Esoteric Ebb! Это открытый проект, и любая помощь приветствуется — будь то исправление опечатки или перевод целой сцены.

> **Language note:** This guide is primarily in Russian since the project is a Russian localization. English summaries are provided in italic where needed.

---

## Содержание

- [Как сообщить об ошибке (Issue)](#как-сообщить-об-ошибке-issue)
- [Как исправить перевод (Pull Request)](#как-исправить-перевод-pull-request)
- [Структура файлов](#структура-файлов)
- [Стиль перевода и глоссарий](#стиль-перевода-и-глоссарий)
- [Локальная проверка](#локальная-проверка)
- [Кодекс поведения](#кодекс-поведения)

---

## Как сообщить об ошибке (Issue)

Нашли неточный перевод, опечатку или сломанный тег? Создайте Issue на GitHub:

1. Перейдите на [вкладку Issues](https://github.com/vzbrodov/esoteric-ebb-ru-local/issues).
2. Нажмите **New Issue** → выберите шаблон **«Ошибка перевода»**.
3. Заполните поля:

| Поле | Пример |
|------|--------|
| **Ключ строки (Key)** | `LL_Intro_0042` |
| **Файл** | `Dialogs.csv` / `UIElements.csv` / … |
| **Оригинал (EN)** | `"You look like you've seen a ghost."` |
| **Текущий RU** | `«Ты выглядишь, будто видел привидение.»` |
| **Предложение** | `«Ты выглядишь так, словно увидел призрака.»` |
| **Контекст** | Сцена в библиотеке, говорит Снелл |

> **Где найти Key:** откройте `localization/Russian/Dialogs.csv` (или другой CSV) в Excel / LibreOffice / VS Code и найдите строку с нужным текстом. Значение первого столбца — это Key.

---

## Как исправить перевод (Pull Request)

*English: Fork the repo, edit CSVs in `localization/Russian/`, validate, and open a PR against `main`.*

### 1. Форк и клонирование

```bash
# Нажмите «Fork» на GitHub, затем:
git clone https://github.com/ВАШ_НИК/esoteric-ebb-ru-local.git
cd esoteric-ebb-ru-local
git remote add upstream https://github.com/vzbrodov/esoteric-ebb-ru-local.git
```

### 2. Создайте ветку

```bash
git checkout -b fix/dialogs-snell-pronouns
# Называйте ветки: fix/<тема> или feat/<тема>
```

### 3. Отредактируйте CSV-файл

Все переведённые файлы находятся в `localization/Russian/`.  
**Редактируйте только последний столбец `RU`** — не трогайте `Key`, `EN`, `Area`, `Speaker`, `Type`.

> ⚠️ **Важно:** Сохраняйте файл в кодировке **UTF-8 с BOM** (в Excel: «Сохранить как» → UTF-8 BOM; в VS Code — статус-бар внизу).  
> Теги `<i>`, `<b>`, `<shake>`, плейсхолдеры `{0}`, `{1}` и пр. должны сохраняться **без изменений**.

### 4. Локальная проверка

```bash
python tools/validate_ru.py
```

Убедитесь, что в выводе **0 ошибок** перед отправкой PR.

### 5. Коммит и пуш

```bash
git add localization/Russian/Dialogs.csv   # только изменённые файлы
git commit -m "fix: исправить местоимения Снелла в сцене LL_Intro"
git push origin fix/dialogs-snell-pronouns
```

### 6. Откройте Pull Request

- На GitHub перейдите в свой форк → нажмите **Compare & pull request**.
- Опишите: что изменено, почему, укажите Key строк если применимо.
- PR направляется в ветку `main` основного репозитория.

---

## Структура файлов

```
localization/Russian/      ← только эти файлы редактируются в PR
  Dialogs.csv              ← диалоги (главный файл, ~76 000 строк)
  UIElements.csv           ← интерфейс
  MiscTexts.csv            ← разные тексты
  ItemTexts.csv            ← предметы
  Feats.csv                ← умения
  SpellTexts.csv           ← заклинания
  NPCInfo.csv              ← NPC
  Popups.csv               ← всплывающие подсказки
  QuestPoints.csv          ← квесты
  SheetInfo.csv            ← лист персонажа
  EntityInfo.csv           ← сущности
  Glossary.csv             ← глоссарий

tools/                     ← вспомогательные скрипты (не трогайте в PR с переводом)
  validate_ru.py           ← валидация всех CSV
  deploy_to_game.py        ← копирование в папку Steam
  build_installer.py       ← сборка .exe установщика

work/                      ← в .gitignore, не коммитится
```

---

## Стиль перевода и глоссарий

Перед правкой обязательно ознакомьтесь с [GLOSSARY.md](GLOSSARY.md) — там зафиксированы:

- **Имена собственные:** Снелл, Эверглейд, Мунгор, Крааид, Вийра, Эттир, Миска, Дарроу и др.
- **Обращения:** Снелл, бродяги, близкие → «ты»; стражники, незнакомцы, Вийра, Эттир → «вы»
- **Мик** обращается к герою: «Хозяин»
- **Посыльный** (не «Отправитель») для роли Sender
- **Типографика:** кавычки «», тире —, буква «ё» везде, без транслитерации
- Нарратор / Chimera / системные реплики → нейтральный тон, обращение на «ты» к игроку

---

## Локальная проверка

Чтобы проверить перевод перед PR:

```bash
# Установите зависимости (если нужно)
pip install -r requirements.txt   # или просто стандартная библиотека Python 3.8+

# Запустите валидатор
python tools/validate_ru.py
```

Вывод покажет:
- Покрытие (сколько строк переведено)
- Несоответствия тегов (`<i>`, `<shake>` и т.д.)
- Несоответствия плейсхолдеров (`{0}`, `{name}`)
- Пустые строки в RU-столбце

**Все ошибки должны быть исправлены до открытия PR.**

Чтобы протестировать в игре, установите [Steam-версию Esoteric Ebb](https://store.steampowered.com/app/1455840/Esoteric_Ebb/) на ветке `localization` и запустите:

```bash
python tools/deploy_to_game.py
```

---

## Кодекс поведения

- Уважайте других участников, даже при разногласиях в стиле перевода.
- В спорных случаях (ты/вы, имя персонажа) открывайте обсуждение в Issue — не правьте молча.
- Не коммитьте оригинальные игровые ресурсы (изображения, аудио, бинарные файлы игры).
- PR только с изменениями в `localization/Russian/` (или `tools/`, `installer/` по отдельному соглашению с мейнтейнером).

---

*Проект создан фанатами для фанатов. Огромное спасибо всем, кто помогает!*  
*This is a fan project. All game content © Kristoffer Bodegård / Esoteric Ebb team.*
