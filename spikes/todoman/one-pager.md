# todoman (pimutils/todoman)

**verdict: cli-surface pass** (shallow - config plumbing blocked deep-write validation in the timebox, not a compiler fence)

## validation
- --help byte-exact (modulo argv[0])
- error paths byte-consistent with oracle across config-discovery failures: identical "No configuration file found" and "Failed to parse file as spec" outputs at every step - the binary tracks oracle behavior exactly through the config machinery
- deep write-path testing blocked on todoman's python-exec config spec details, not on any binary-oracle divergence

## notes
closure is the khal stack (icalendar/tzdata/urwid) minus the heaviness - compiles clean. urwid in closure means interactive `todo` ui paths exist but were not exercised.
