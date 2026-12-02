#!/usr/bin/env python3
"""Reproduce the FCL-v1 change on an ANTE 1.1.0+1.20.1 merged JAR."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile

TARGET = 'fabric-mtrsteamloco.mixins.json'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve() or args.output.exists():
        parser.error('Output must be a new file, not the input or an existing file.')
    with ZipFile(args.input) as src:
        names = src.namelist()
        if len(names) != len(set(names)) or src.testzip() is not None:
            raise ValueError('Invalid JAR or duplicate entries')
        if any(re.fullmatch(r'META-INF/[^/]+\.(SF|RSA|DSA|EC)', n, re.I) for n in names):
            raise ValueError('Signed JAR; refusing to invalidate its signature')
        meta = json.loads(src.read('fabric.mod.json'))
        if meta.get('id') != 'mtrsteamloco' or meta.get('version') != '1.1.0+1.20.1' or TARGET not in meta.get('mixins', []):
            raise ValueError('Unexpected mod id, version, or mixin configuration')
        old = src.read(TARGET)
        cfg = json.loads(old)
        if cfg.get('client', []).count('GLFWMixin') != 1:
            raise ValueError('Expected one GLFWMixin entry in client array')
        new, count = re.subn(rb'(?m)^[ \t]*"GLFWMixin",[ \t]*\r?\n', b'', old)
        cfg['client'].remove('GLFWMixin')
        if count != 1 or json.loads(new) != cfg:
            raise ValueError('Unexpected JSON layout; no output written')
        with ZipFile(args.output, 'x') as dst:
            dst.comment = src.comment
            for entry in src.infolist():
                dst.writestr(entry, new if entry.filename == TARGET else src.read(entry))
    with ZipFile(args.input) as src, ZipFile(args.output) as dst:
        assert src.namelist() == dst.namelist() and dst.testzip() is None
        assert [n for n in src.namelist() if src.read(n) != dst.read(n)] == [TARGET]
    print(f'Patched and verified: {args.output}')

if __name__ == '__main__':
    main()
