"""
File: runner.py
Creator: Fatemehsadat Mortazavi
Purpose: Run chapter studies and generate consistently named artifacts.

Educational implementation; see docs/ for assumptions and provenance.
"""

from __future__ import annotations
import importlib
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from .catalog import CHAPTERS, lesson_path


def export_result(frame, x, y, output_dir, stem="results", title="Solar Plant Lab study"):
    """Save a study dataframe and an editable-source visualization.

    Parameters
    ----------
    frame : pandas.DataFrame
        Computed study with self-describing column units.
    x, y : str
        Columns for the plot.
    output_dir : path-like
        User-selected output directory.
    stem, title : str
        Filename stem and plot title.

    Returns
    -------
    pathlib.Path
        Generated CSV path.
    """
    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / f"{stem}.csv"
    frame.to_csv(file, index=False)
    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    if pd.api.types.is_numeric_dtype(frame[x]):
        # Scatter is honest for repeated/unsorted x in parameter sweeps.
        ax.scatter(frame[x], frame[y], s=13, color="#087e8b", alpha=0.8)
    else:
        ax.barh(frame[x].astype(str), frame[y], color="#087e8b")
        ax.invert_yaxis()
    ax.set(xlabel=x, ylabel=y, title=title) if pd.api.types.is_numeric_dtype(frame[x]) else ax.set(
        xlabel=y, title=title
    )
    ax.grid(alpha=0.22)
    ax.set_axisbelow(True)
    fig.savefig(folder / f"{stem}.png", dpi=180)
    plt.close(fig)
    return file


def run_chapter(number, output_root="outputs"):
    """Import and execute one chapter.

    Parameters
    ----------
    number : int
        Chapter number in the catalog.
    output_root : path-like
        Root folder for generated outputs.

    Returns
    -------
    pathlib.Path
        Result CSV. No source files are overwritten.
    """
    slug, title, _ = CHAPTERS[number]
    module = importlib.import_module(lesson_path(number))
    frame, x, y = module.study()
    if frame.empty:
        raise ValueError(f"Empty result for chapter {number}.")
    path = export_result(frame, x, y, Path(output_root) / f"ch{number:02d}_{slug}", title=title)
    print(f"Chapter {number:02d}: {path}")
    return path
