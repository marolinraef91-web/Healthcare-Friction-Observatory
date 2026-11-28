"""Run the whole pipeline: raw -> processed -> curated.

    python src/run_pipeline.py

Stops at the first failed quality check.
"""
import time

import build_curated
import etl_mimic
import etl_nhamcs
import etl_opd
import etl_pcr

STEPS = [
    ("nhamcs", etl_nhamcs.main),
    ("mimic", etl_mimic.main),
    ("opd", etl_opd.main),
    ("pcr", etl_pcr.main),
    ("curated", build_curated.main),
]


def main():
    start = time.time()
    for name, step in STEPS:
        t = time.time()
        print(f"\n=== {name} ===")
        step()
        print(f"--- {name} done in {time.time() - t:.1f}s")
    print(f"\nPipeline finished in {time.time() - start:.1f}s")


if __name__ == "__main__":
    main()
