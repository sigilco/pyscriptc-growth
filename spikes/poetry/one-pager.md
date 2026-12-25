# poetry spike

date: 2026-12-25
verdict: blocked-on-compiler - the first shim-counterexample, filed as pyscriptc#2517

## what it is

the dependency-management and packaging tool. 92 vendored units incl cleo/poetry-core. tier-1 target added to the queue post-funnel-inversion.

## the crash

even with the island-entry shim, the compile hard-crashes during LOWERING itself:

    package.py:820 _lower_one_unit -> module_driver -> _drain_instances
    _classes.py:2996: self.classes[owner] - KeyError: 'BaseMarker'

BaseMarker is poetry-core's version-constraint base class. the class-registry drain hits an owner whose record never registered - ordering or cross-module resolution gap at closure scale. filed as #2517 with the traceback.

## why this matters precisely because it is the exception

every other compile-side failure in the corpus converts via the shim because they fire in validation/analysis phases that island-routing skips. this one fires in lowering itself, before plane assignment can matter. the shim's coverage boundary is now mapped: validation-phase crashes and refusals bypass; lowering-phase crashes do not. #2517 is therefore the sole remaining compile-side gate class with queue evidence - its blast radius is whatever fraction of real closures have class graphs tangled enough to hit the registry ordering, which the poetry-scale ones plausibly do.
