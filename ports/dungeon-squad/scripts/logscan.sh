#!/bin/bash
L="/mnt/d/wendang/默认项目/ds-port/build/run-1.log"
echo "== exception/error headers"
grep -n -E 'Exception|exception|Error|error|Failed|failed|Cannot|cannot|Addressable|addressable|aa/|atlas|Atlas' "$L" | head -60
echo "== first 80 lines"
sed -n '1,80p' "$L"
