#!/bin/sh
# Run the whole test suite, one process per file. Usage: sh run_tests.sh
py=.venv/Scripts/python
out=$(mktemp -d)
run() {
  name=$1; shift
  $py -m pytest -q -p no:cacheprovider "$@" >"$out/$name" 2>&1 || touch "$out/failed"
}
for f in tests/test_*.py; do
  case $f in
    tests/test_ui.py)
      run ui_layout "$f" -k overflows &
      run ui_files "$f" -k "(export or output or study or file_that) and not overflows" &
      run ui_behaviour "$f" -k "not (overflows or export or output or study or file_that)" & ;;
    *) run "$(basename "$f" .py)" "$f" & ;;
  esac
done
wait
for f in "$out"/*; do [ -s "$f" ] && echo "$(basename "$f"): $(tail -n 1 "$f")"; done
if [ -e "$out/failed" ]; then grep -h -E "^(E  |FAILED|ERROR)" "$out"/*; exit 1; fi
