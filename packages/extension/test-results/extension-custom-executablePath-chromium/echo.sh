#!/bin/bash
echo "Custom exec args: $@" > "$(dirname "$0")/output.txt"