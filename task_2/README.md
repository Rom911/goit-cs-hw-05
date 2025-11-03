
---

# MapReduce Word Frequency Analyzer

### (Python + Multithreading + Visualization)

## 📌 EN — Description

This project downloads text from a user-provided URL, analyzes word frequency using a **MapReduce-style pipeline with multithreading**, and visualizes the most frequent words using `matplotlib`.

✅ Key features:

* Fetch text from URL
* Map → Shuffle → Reduce word frequency processing
* Multithreading via `ThreadPoolExecutor`
* Horizontal bar chart visualization of top-N words
* CLI arguments (`--url`, `--top`, `--workers`)
* Logging + basic error handling
* PEP-8 compatible

---

## ✅ Requirements

Install dependencies:

```bash
pip install requests matplotlib
```

Python ≥ 3.9 recommended.

---

## 🚀 Usage

### Run:

```bash
python mapreduce_words.py --url <TEXT_URL> --top 10 --workers 8
```

Example (Moby-Dick from Project Gutenberg):

```bash
python mapreduce_words.py --url https://www.gutenberg.org/cache/epub/2701/pg2701.txt --top 10 --workers 8
```

Arguments:

| Argument    | Description                               |
| ----------- | ----------------------------------------- |
| `--url`     | URL to download text (required)           |
| `--top`     | Number of top words to show (default: 10) |
| `--workers` | Threads used in Map phase (default: 8)    |
| `--no-show` | Do not show chart window                  |

Example without visualization:

```bash
python mapreduce_words.py --url <URL> --top 20 --no-show
```

---

## 📊 Output

1. Console:
   Shows top N most-frequent words:

```
            the : 5800
             of : 3400
              a : 2300
          ...
```

2. Visualization:
   Horizontal bar chart displaying top-N words.

---

## 📂 Project Structure

```
mapreduce_words.py
README.md
```

---

## 🧠 How It Works

1. **Map phase** — Each worker thread:

   * tokenizes text chunk → counts local words

2. **Shuffle + Reduce** — Counters are merged into a global frequency map

3. **Visualization** — matplotlib bar chart

---

## ❗ Error handling

* Invalid URL → logged + process exits safely
* Text parsing issues → logged

---

# 📌 UA — Опис

Цей проєкт завантажує текст за URL-адресою, аналізує частоту слів за допомогою підходу **MapReduce з багатопоточністю**, та будує графік найчастіших слів через `matplotlib`.

✅ Основні можливості:

* Завантаження тексту з URL
* Обробка Map → Shuffle → Reduce
* Багатопоточність (`ThreadPoolExecutor`)
* Візуалізація топ-слів
* Аргументи командного рядка
* Логування та обробка помилок
* Відповідність PEP-8

---

## ✅ Вимоги

Встановіть залежності:

```bash
pip install requests matplotlib
```

Рекомендований Python ≥ 3.9

---

## 🚀 Запуск

### Команда:

```bash
python mapreduce_words.py --url <TEXT_URL> --top 10 --workers 8
```

Приклад (Мобі Дік):

```bash
python mapreduce_words.py --url https://www.gutenberg.org/cache/epub/2701/pg2701.txt --top 10 --workers 8
```

Аргументи:

| Аргумент    | Опис                                      |
| ----------- | ----------------------------------------- |
| `--url`     | URL для завантаження тексту (обов’язково) |
| `--top`     | Кількість топ слів (за замовчуванням 10)  |
| `--workers` | Кількість потоків (за замовчуванням 8)    |
| `--no-show` | Не показувати графік                      |

Без графіку:

```bash
python mapreduce_words.py --url <URL> --top 20 --no-show
```

---

## 📊 Результат

1. Консоль:
   відображає частотність слів

```
            the : 5800
             of : 3400
              a : 2300
          ...
```

2. Графік:
   Горизонтальний bar-chart топ-слів.

---

## 📂 Структура

```
mapreduce_words.py
README.md
```

---

## 🧠 Як це працює

1. **Map** — кожен потік:

   * токенізує частину тексту
   * рахує локальні слова

2. **Shuffle + Reduce** — локальні результати об’єднуються

3. **Візуалізація** — matplotlib діаграма

---

## ❗ Обробка помилок

* Некоректний URL → лог + завершення
* Проблеми декодування → лог

---
