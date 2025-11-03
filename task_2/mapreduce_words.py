#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mapreduce_words.py
Download text from URL, count word frequencies via a MapReduce-style pipeline,
use multithreading for the Map phase, and visualize top-N words with matplotlib.

Usage:
  python mapreduce_words.py --url https://www.gutenberg.org/cache/epub/2701/pg2701.txt --top 10 --workers 8
"""

from __future__ import annotations

import argparse
import logging
import re
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Iterable, List

import matplotlib.pyplot as plt
import requests


# ----------- Utilities -----------

WORD_RE = re.compile(r"[a-zA-Z']+")  # keep letters and apostrophes (e.g., don't, it's)


def setup_logging(verbose: bool = True) -> None:
    level = logging.INFO if verbose else logging.WARNING
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def fetch_text(url: str, timeout: int = 30) -> str:
    """Download raw text from a URL."""
    logging.info("Downloading: %s", url)
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    # try to decode as text; requests handles encoding detection
    return resp.text


def tokenize(line: str) -> List[str]:
    """Extract lowercase tokens from a single line."""
    return [w.lower() for w in WORD_RE.findall(line)]


def chunkify(lines: List[str], parts: int) -> List[List[str]]:
    """Split list into N nearly equal chunks."""
    parts = max(1, parts)
    k, m = divmod(len(lines), parts)
    return [lines[i * k + min(i, m):(i + 1) * k + min(i + 1, m)] for i in range(parts)]


# ----------- Map / Shuffle / Reduce -----------

def map_worker(lines: Iterable[str]) -> Counter:
    """
    Map phase worker.
    For a chunk of lines, produce a Counter(word -> local_count).
    """
    local = Counter()
    for line in lines:
        local.update(tokenize(line))
    return local


def map_reduce_count(text: str, workers: int) -> Counter:
    """
    MapReduce-style word count:
      - Split text to lines and chunk to workers.
      - Map (in threads) -> local Counters.
      - Reduce by summing Counters.
    """
    lines = text.splitlines()
    chunks = chunkify(lines, workers)

    logging.info("Lines: %d | Workers: %d | Chunks: %d", len(lines), workers, len(chunks))

    total = Counter()
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = [pool.submit(map_worker, ch) for ch in chunks]
        for f in as_completed(futures):
            try:
                total.update(f.result())
            except Exception as exc:  # safety: never break the whole run
                logging.error("Worker failed: %s", exc)

    return total


# ----------- Visualization -----------

def visualize_top_words(freqs: Counter, top_n: int = 10) -> None:
    """Plot horizontal bar chart for top-N words."""
    top = freqs.most_common(top_n)
    if not top:
        logging.warning("No data to visualize")
        return

    words, counts = zip(*top)
    plt.figure(figsize=(10, 6))
    plt.barh(words, counts)            # default style is fine
    plt.gca().invert_yaxis()           # most frequent on top
    plt.xlabel("Frequency")
    plt.ylabel("Words")
    plt.title(f"Top {top_n} Most Frequent Words")
    plt.tight_layout()
    plt.show()


# ----------- CLI -----------

def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="MapReduce word frequency analysis with multithreading"
    )
    ap.add_argument("--url", required=True, help="URL to a plain-text resource")
    ap.add_argument("--top", type=int, default=10, help="How many top words to show")
    ap.add_argument(
        "--workers",
        type=int,
        default=8,
        help="Number of threads for the Map phase (default: 8)",
    )
    ap.add_argument("--no-show", action="store_true", help="Do not open matplotlib window")
    return ap.parse_args()


def main() -> None:
    setup_logging(True)
    args = parse_args()

    try:
        text = fetch_text(args.url)
    except Exception as e:
        logging.exception("Failed to download text: %s", e)
        sys.exit(1)

    freqs = map_reduce_count(text, workers=args.workers)

    # Print a compact top-N table in console
    logging.info("Top %d words:", args.top)
    for w, c in freqs.most_common(args.top):
        print(f"{w:>15} : {c}")

    if not args.no_show:
        visualize_top_words(freqs, top_n=args.top)


if __name__ == "__main__":
    main()
