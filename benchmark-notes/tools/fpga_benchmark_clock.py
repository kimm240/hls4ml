#!/usr/bin/env python3
"""Append-only event recorder for measured benchmark development and runs."""
import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def boot_id():
    p = Path('/proc/sys/kernel/random/boot_id')
    return p.read_text().strip() if p.exists() else None


def event(kind, **fields):
    return dict(kind=kind, utc=utc(), monotonic_ns=time.monotonic_ns(),
                boot_id=boot_id(), **fields)


def append(path, obj):
    # O_EXCL at start avoids silently overwriting previous measurements.
    with open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(obj, sort_keys=True) + '\n')
        f.flush()
        os.fsync(f.fileno())


def load(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    start = commands.add_parser('start')
    start.add_argument('ledger'); start.add_argument('--spec', required=True)
    start.add_argument('--model', required=True); start.add_argument('--target', required=True)
    start.add_argument('--weights'); start.add_argument('--note', default='')
    run = commands.add_parser('run')
    run.add_argument('ledger'); run.add_argument('--phase', required=True)
    finish = commands.add_parser('finish')
    finish.add_argument('ledger'); finish.add_argument('--evidence', required=True)
    finish.add_argument('--outcome', choices=['passed', 'failed'], required=True)
    show = commands.add_parser('show'); show.add_argument('ledger')
    raw = sys.argv[1:]
    command_args = []
    if raw and raw[0] == 'run' and '--' in raw:
        boundary = raw.index('--')
        command_args, raw = raw[boundary + 1:], raw[:boundary]
    a = parser.parse_args(raw)
    if a.command == 'start':
        spec = Path(a.spec)
        data = event('spec_received', spec=str(spec.resolve()), spec_sha256=digest(spec),
                     model=a.model, target=a.target, note=a.note,
                     weights_sha256=digest(a.weights) if a.weights else None,
                     session_id=str(uuid.uuid4()))
        fd = os.open(a.ledger, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(json.dumps(data, sort_keys=True) + '\n'); f.flush(); os.fsync(f.fileno())
        return 0
    entries = load(a.ledger)
    if not entries or entries[0]['kind'] != 'spec_received':
        raise ValueError('invalid ledger')
    if a.command == 'show':
        print(json.dumps({'events': entries, 'note': 'Elapsed time is valid only on the same boot; wall time includes idle time and is not agent compute time.'}, indent=2))
        return 0
    if any(e['kind'] == 'verification_passed' for e in entries):
        raise ValueError('ledger already finished')
    if a.command == 'run':
        args = command_args
        if not args: parser.error('run requires command after --')
        run_id = str(uuid.uuid4())
        begin = event('phase_started', phase=a.phase, argv=args, run_id=run_id)
        append(a.ledger, begin)
        try:
            result = subprocess.run(args, check=False)
            rc = result.returncode
        except OSError as e:
            rc = 127
            print(str(e), file=sys.stderr)
        end = event('phase_finished', phase=a.phase, run_id=run_id, returncode=rc,
                    elapsed_seconds=(time.monotonic_ns() - begin['monotonic_ns']) / 1e9)
        append(a.ledger, end)
        return rc if rc >= 0 else 128 - rc
    evidence = Path(a.evidence)
    start_event = entries[0]
    now = event('verification_' + a.outcome, evidence=str(evidence.resolve()),
                evidence_sha256=digest(evidence))
    if now['boot_id'] is not None and now['boot_id'] == start_event['boot_id']:
        now['elapsed_since_spec_seconds'] = (now['monotonic_ns'] - start_event['monotonic_ns']) / 1e9
    else:
        now['elapsed_since_spec_seconds'] = None
        now['elapsed_unavailable_reason'] = 'boot identity unavailable or changed'
    append(a.ledger, now)
    return 0


if __name__ == '__main__':
    sys.exit(main())
