#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
async_sort_files.py
Асинхронне сортування файлів за розширеннями:
source/**/*  -->  output/<ext>/*  (або _no_ext)

Запуск:
  python async_sort_files.py --source /path/to/src --output /path/to/dst --workers 64
"""

from __future__ import annotations
import argparse
import asyncio
import logging
import os
import shutil
from pathlib import Path
from typing import Iterable, List

LOG_FILE = "sorter.log"


def setup_logging(verbose: bool = True) -> None:
    """Configure logging to console + file."""
    fmt = "%(asctime)s | %(levelname)-8s | %(message)s"
    datefmt = "%Y-%m-%d %H:%M:%S"
    level = logging.INFO

    handlers = [logging.FileHandler(LOG_FILE, encoding="utf-8")]
    if verbose:
        handlers.append(logging.StreamHandler())

    logging.basicConfig(level=level, format=fmt, datefmt=datefmt, handlers=handlers)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Асинхронне сортування файлів за розширеннями."
    )
    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Вихідна папка з файлами (буде прочитана рекурсивно)",
    )
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Цільова папка для відсортованих файлів",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=max(32, (os.cpu_count() or 4) * 8),
        help="Кількість одночасних копіювань (default: ~32 або 8×CPU)",
    )
    return parser.parse_args()


def target_subdir_for(file_path: Path) -> str:
    """Return subfolder name by file extension (lowercased, without dot)."""
    ext = file_path.suffix.lower().lstrip(".")
    return ext if ext else "_no_ext"


async def copy_file(src: Path, dst_dir: Path, sem: asyncio.Semaphore) -> None:
    """
    Copy one file into dst_dir/<ext>/ with metadata (copy2).
    Uses asyncio.to_thread to offload blocking I/O to threadpool.
    """
    subdir = target_subdir_for(src)
    target_dir = dst_dir / subdir

    try:
        # creating directories may also block on network FS
        await asyncio.to_thread(target_dir.mkdir, parents=True, exist_ok=True)

        target_path = target_dir / src.name

        # If a file with same name exists — overwrite by default.
        # (If потрібна унікалізація — можна додати суфікси тут.)
        async with sem:
            await asyncio.to_thread(shutil.copy2, src, target_path)

        logging.info("COPIED: %s  ->  %s", src, target_path)

    except Exception as e:  # noqa: BLE001 (тут свідомо перехоплюємо все і логуємо)
        logging.error("FAILED: %s -> %s | %s", src, target_dir, e)


async def read_folder(source: Path, output: Path, workers: int) -> None:
    """
    Recursively collect files under source and schedule async copies to output/<ext>/...
    """
    if not source.exists() or not source.is_dir():
        raise FileNotFoundError(f"Вихідна папка не існує або це не директорія: {source}")

    # Ensure output exists
    await asyncio.to_thread(output.mkdir, parents=True, exist_ok=True)

    # Collect all files (blocking walk in thread)
    def _collect_files(root: Path) -> List[Path]:
        files: List[Path] = []
        for p in root.rglob("*"):
            # Пропускаємо папки та симлінки на каталоги
            if p.is_file():
                files.append(p)
        return files

    files = await asyncio.to_thread(_collect_files, source)
    logging.info("Знайдено файлів: %d", len(files))
    if not files:
        return

    sem = asyncio.Semaphore(max(1, workers))
    tasks = [copy_file(f, output, sem) for f in files]
    # Run in chunks to avoid creating too many tasks at once (optional micro-optimization)
    CHUNK = 10_000
    for i in range(0, len(tasks), CHUNK):
        await asyncio.gather(*tasks[i : i + CHUNK])


async def amain() -> None:
    args = parse_args()
    setup_logging(verbose=True)

    source = args.source.resolve()
    output = args.output.resolve()

    logging.info("SOURCE: %s", source)
    logging.info("OUTPUT: %s", output)
    logging.info("WORKERS: %d", args.workers)

    try:
        await read_folder(source, output, workers=args.workers)
        logging.info("Готово ✅")
    except Exception as e:  # noqa: BLE001
        logging.exception("Критична помилка: %s", e)


def main() -> None:
    # Windows-safe event loop start
    asyncio.run(amain())


if __name__ == "__main__":
    main()
