#!/usr/bin/env python3
"""Measure a rectangular section run using the validation case's force window."""
import argparse
import json
from pathlib import Path
from statistics import fmean
import sys

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', type=Path)
    parser.add_argument('--project', required=True, type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.project.resolve() / 'tools/solver'))
    import run
    import setup

    history = run.monitors(args.case, setup.load(args.case), max_points=None)['forces']
    if not history or not history.get('Cl'):
        parser.exit(1, 'No force samples found. Check log.foamRun.\n')
    count = max(1, min(200, len(history['Cl']) // 10))
    print(json.dumps({key: fmean(history[key][-count:]) for key in ('Cl','Cd')} |
                     {'averaged_samples': count}, indent=2))

if __name__ == '__main__':
    main()
