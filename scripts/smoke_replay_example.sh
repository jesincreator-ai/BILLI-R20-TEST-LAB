#!/usr/bin/env sh
set -eu

PYTHONPATH=. python -m billi.replay_cli examples/billi-envelope.json --compact
