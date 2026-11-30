#!/usr/bin/env python3
"""Git-independent numerical, figure and document rebuild in a disposable copy.

This regenerates publication outputs from stored aggregate inputs. Original
source extraction, PDF rendering and clinical validation are separate checks.
"""
import argparse
import ast
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLOTS = ('plot_single_dose_pd.py', 'plot_decision_tree.py',
         'plot_evidence_composites.py', 'plot_recovery_robustness.py',
         'export_frontiers_figures.py', 'plot_workflow_validation.py')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def calculation_order():
    tree = ast.parse((ROOT/'scripts/run_reproducibility_check.py').read_text())
    return next(ast.literal_eval(node.value) for node in tree.body
                if isinstance(node, ast.Assign) and any(
                    isinstance(target, ast.Name) and target.id == 'CALCULATE'
                    for target in node.targets))


def document_content(path):
    """Ignore ZIP timestamps/core creation metadata, compare actual document parts."""
    with zipfile.ZipFile(path) as archive:
        return {name: hashlib.sha256(archive.read(name)).hexdigest()
                for name in archive.namelist() if name.startswith('word/')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=('numerical', 'figures', 'documents', 'all'), default='all')
    parser.add_argument('--document-python', default=sys.executable,
                        help='Optional separate interpreter for Word generation')
    args = parser.parse_args()
    reports = ROOT/'outputs/rebuild'
    reports.mkdir(parents=True, exist_ok=True)
    cache = reports/'matplotlib-cache'
    cache.mkdir(exist_ok=True)
    env = dict(os.environ, MPLCONFIGDIR=str(cache), XDG_CACHE_HOME=str(cache),
               PYTHONDONTWRITEBYTECODE='1')
    data_before = {str(p.relative_to(ROOT)): sha(p) for p in (ROOT/'data').glob('*') if p.is_file()}
    commands = []

    def run(script, *extra, interpreter=sys.executable):
        command = [interpreter, str(ROOT/'scripts'/script), *extra]
        result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
        commands.append({'script': script, 'arguments': list(extra), 'interpreter': interpreter,
                         'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
        print(script, result.returncode, flush=True)
        (reports/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
        if result.returncode:
            raise RuntimeError(f'{script} failed: {result.stderr or result.stdout}')

    if args.stage in ('numerical', 'all'):
        for script in calculation_order():
            run(script)
        run('validate_workflow_simulation.py')
        run('audit_simulation_reference.py')
        for script in ('validate_data.py', 'validate_decision_gates.py',
                       'audit_manuscript_numbers.py', 'audit_uncertainty_inputs.py'):
            run(script)
        changed = [name for name, digest in data_before.items() if sha(ROOT/name) != digest]
        if changed:
            raise RuntimeError('Numerical regeneration changed stored data: '+', '.join(changed))
    if args.stage in ('figures', 'all'):
        for script in PLOTS:
            run(script)
    if args.stage in ('documents', 'all'):
        run('build_supplementary_draft.py')
        run('build_frontiers_manuscript.py', interpreter=args.document_python)
        run('build_frontiers_manuscript.py', '--check', interpreter=args.document_python)
        run('build_validation_supplement.py', interpreter=args.document_python)
    output_files = {}
    for folder in ('outputs/figures', 'outputs/manuscript/frontiers', 'outputs/validation/simulation'):
        for path in sorted((ROOT/folder).rglob('*')):
            if path.is_file() and path.suffix in ('.png', '.svg', '.pdf', '.docx', '.md', '.json', '.csv'):
                item = {'sha256': sha(path), 'bytes': path.stat().st_size}
                if path.suffix == '.docx':
                    item['word_parts_sha256'] = document_content(path)
                output_files[str(path.relative_to(ROOT))] = item
    versions = {}
    for name in ('matplotlib', 'numpy', 'Pillow', 'python-docx', 'lxml'):
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = 'not installed in orchestration interpreter'
    report = {'stage': args.stage, 'python': sys.version, 'packages': versions,
              'numerical_files_compared': len(data_before) if args.stage in ('numerical', 'all') else 0,
              'calculation_scripts': len(calculation_order()), 'outputs': output_files,
              'not_established': ['original source extraction accuracy', 'independent human verification',
                                  'clinical usefulness', 'cross-platform portability',
                                  'pixel-identical PDF rendering']}
    (reports/'rebuild_report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(f'PASS {args.stage}; {len(output_files)} publication output files inventoried')


if __name__ == '__main__':
    main()
