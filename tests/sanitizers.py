"""Sanitizer flags for the host-compiled C tests.

AddressSanitizer hangs at start-up on some macOS releases (seen on macOS 26.7
with Apple clang 17): even an empty program never reaches main, so the C
tests used to time out (or, for the protocol peer, wait forever). Probe it
once with a 5 s limit; if it does not run, keep UndefinedBehaviorSanitizer
only. Linux and earlier macOS keep both.
"""
from __future__ import annotations

import functools
import os
import subprocess
import tempfile
from pathlib import Path


@functools.lru_cache(maxsize=None)
def sanitizer_flags(cc: str) -> tuple[str, ...]:
    with tempfile.TemporaryDirectory() as tmp:
        source, binary = Path(tmp) / 'probe.c', Path(tmp) / 'probe'
        source.write_text('int main(void) { return 0; }\n')
        try:
            subprocess.run([cc, '-fsanitize=address,undefined', str(source), '-o', str(binary)],
                           check=True, capture_output=True, timeout=60)
            subprocess.run([str(binary)], check=True, capture_output=True, timeout=5,
                           env={**os.environ, 'ASAN_OPTIONS': 'detect_leaks=0'})
            return ('-fsanitize=address,undefined',)
        except (subprocess.SubprocessError, OSError):
            return ('-fsanitize=undefined',)
