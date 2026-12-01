# Sourced by the plugin's hooks. jig's Python: the first of python3, python and py -3 that runs
# Python 3.10+, the lookup jig's git hooks make, each name as the shell resolves it. On Windows
# the first two may be the Store's stub, which only prints "Python was not found". Sets $py,
# empty when none runs.
py=
for c in python3 python "py -3"; do
  $c -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1 && { py=$c; break; }
done
