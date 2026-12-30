"""Generic playtest.py runner template wrapping probe_fixture.mjs. Requires Node 22+."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from production import digest, fingerprint, require


def contract():
    probe = Path(__file__).with_name('probe_fixture.mjs')
    node = subprocess.check_output(['node', '--version'], text=True).strip()
    return {
        'goal': 'Increase minimum traversal timing window while preserving routes and omission failure',
        'evidence': 'fixture',
        'conditions': {
            'harness': fingerprint(probe)['sha256'],
            'node': node,
            'delays_ms': {'ordinary': 150, 'tight': 260},
        },
        'scenarios': ['ordinary', 'tight'],
        'repeats': 2,
        'limit': 6,
        'timeout': 30,
        'metric': 'minWindowMs',
        'direction': 'max',
        'margin': 5.0,
        'checks': ['distinctRoutes', 'allCleared', 'speedProgression', 'noFreePassOnOmission'],
    }


def main():
    if sys.argv[1:2] == ['--contract']:
        print(json.dumps(contract(), indent=2))
        return 0
    if len(sys.argv) != 2:
        raise ValueError('Usage: python3 -B probe_runner.py BUILD_DIR | --contract')

    request = json.load(sys.stdin)
    # This runner executes a synthetic program. A requested scope is a
    # precondition, never a source of observations.
    require(request.get('evidence') == 'fixture', 'synthetic probe supports fixture evidence only')
    probe = Path(__file__).with_name('probe_fixture.mjs')
    settings = request['conditions']
    require(settings['harness'] == fingerprint(probe)['sha256'], 'reinitialize after probe changes')
    node = subprocess.check_output(['node', '--version'], text=True).strip()
    require(settings['node'] == node, 'node version changed')

    build = Path(sys.argv[1])
    scenarios = {}
    level = None
    harness_hash = hashlib.sha256(probe.read_bytes()).hexdigest()
    source_hash = hashlib.sha256((build / 'config.json').read_bytes()).hexdigest()
    for name in request['scenarios']:
        delay = settings['delays_ms'][name]
        run = subprocess.run(
            ['node', str(probe), str(build), '--delay-ms', str(delay)],
            capture_output=True,
            text=True,
            encoding='utf-8',
        )
        require(run.returncode in (0, 1), 'probe unavailable: ' + run.stdout[:400] + run.stderr[:400])
        report = json.loads(run.stdout)
        require(report['status'] == ('pass' if run.returncode == 0 else 'fail'), 'probe status mismatch')
        level = report.get('level')
        require(level == 'fixture', 'probe did not supply fixture evidence')
        require(report.get('source_sha256') == source_hash and report.get('harness_sha256') == harness_hash
                and report.get('node') == node, 'probe source, harness or runtime changed')
        require(report['metrics']['delayMs'] == delay, 'probe condition mismatch')
        route_sig = digest([t['routeHash'] for t in report['trials']])
        scenarios[name] = {
            'level': level,
            'limits': report['limits'],
            'source_sha256': source_hash,
            'harness_sha256': harness_hash,
            'report_sha256': hashlib.sha256(run.stdout.encode('utf-8')).hexdigest(),
            'minWindowMs': report['metrics']['minWindowMs'],
            'checks': report['checks'],
            'match': route_sig,
            'run_id': report['run_id'],
            'observation': f"delay={delay}ms minWindow={report['metrics']['minWindowMs']}ms cleared={report['metrics']['cleared']}/{report['metrics']['possible']}",
        }
    print(json.dumps({
        'conditions': settings,
        'evidence': level,
        'scenarios': scenarios,
    }))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
