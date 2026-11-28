#!/usr/bin/env python3
"""Regenerate metrics, validate them, and require unchanged tracked data bytes.

Run in a clean disposable clone: calculation scripts overwrite derived CSVs.
Optional figures are rebuilt but not subjected to byte comparison because PDF
metadata can vary. This is software reproducibility, not source re-extraction.
"""
import argparse
import hashlib
import importlib.metadata
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CALCULATE = (
    'calculate_zerlasiran_metrics.py', 'calculate_repeat_dose_metrics.py',
    'calculate_pd_metrics.py', 'calculate_lepodisiran_metrics.py',
    'calculate_olpasiran_figure_metrics.py', 'calculate_pd_censoring_summary.py',
    'calculate_threshold_sensitivity.py', 'calculate_common_window_auec.py',
    'calculate_auec_sensitivity.py', 'calculate_olpasiran_day57_sensitivity.py',
    'explore_recovery_robustness.py', 'reevaluate_recovery_evidence.py',
    'check_rounding_precision.py')
CHECK = ('validate_data.py', 'validate_decision_gates.py',
         'audit_manuscript_numbers.py', 'audit_uncertainty_inputs.py',
         'test_olpasiran_second_read.py', 'test_evidence_composites.py',
         'test_decision_tree_content.py', 'test_recovery_robustness.py',
         'test_recovery_reevaluation.py', 'test_lepodisiran_visit_audit.py',
         'test_rounding_precision.py')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figures', action='store_true')
    args = parser.parse_args()
    if git('status', '--porcelain'):
        parser.error('Use a clean disposable clone; working tree is not clean')
    names = git('ls-files', 'data').splitlines()
    before = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in names}
    print('Python:', sys.version, flush=True)
    print('Commit:', git('rev-parse', 'HEAD'), flush=True)
    if args.figures:
        for package in ('matplotlib', 'numpy', 'Pillow'):
            print(package + ':', importlib.metadata.version(package), flush=True)
    steps = list(CALCULATE)
    if args.figures:
        steps += ['plot_single_dose_pd.py', 'plot_decision_tree.py', 'plot_evidence_composites.py',
                  'plot_recovery_robustness.py']
    for script in steps + list(CHECK):
        print('Running:', script, flush=True)
        subprocess.run([sys.executable, str(ROOT/'scripts'/script)], cwd=ROOT, check=True)
    changed = [name for name, digest in before.items()
               if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest]
    if changed:
        raise RuntimeError('Tracked data changed after regeneration: ' + ', '.join(changed))
    print(f'PASS: {len(before)} tracked data files byte-identical after regeneration.', flush=True)
    print('Not tested: PDF transcription, independent figure reading, Word rendering, '
          'clinical validity, publisher rights, or fresh dependency installation.', flush=True)


if __name__ == '__main__':
    main()
