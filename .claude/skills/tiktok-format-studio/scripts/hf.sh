#!/bin/bash
# HyperFrames-Aufruf mit fester Version: hf.sh <lint|check|render|snapshot ...> (im Projektordner ausführen)
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
exec npx --yes hyperframes@0.10.59 "$@"
