# Sourced by the plugin's hooks. jig's Python, the lookup jig's git hooks make: python3, except on
# Windows, where it is the first of python3, python and py -3 that runs Python 3.9+, each name as
# the shell resolves it: the first two may be the Store's stub, which only prints "Python was not
# found". Sets $py, empty when none runs.
case $(uname -s) in
  MINGW*|MSYS*|CYGWIN*)
    py=
    for c in python3 python "py -3"; do
      $c -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1 && { py=$c; break; }
    done;;
  *) py=python3;;
esac
