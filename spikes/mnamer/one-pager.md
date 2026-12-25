# mnamer spike one-pager

- project: jkwill87/mnamer
- closure: mnamer 2.7.2 + guessit, rebulk, attrs/cattrs, requests-cache, dateutil - pure python
- outcome: blocked-on-compiler (compile refusal - PS1001 annotation fences)

## what happened

two compile attempts, both instructive:

1. partial closure (teletype/requests-cache/url-normalize missed in vendoring):
   compiled and emitted a binary - which then failed at runtime with
   ModuleNotFoundError: teletype. lesson: closure omissions are silent at compile
   time (#2504's surface) and only surface as runtime import errors.
2. full closure: compile REFUSES - outcome 'fences', no binary, rc=0 (the #2513
   silent-non-emission defect, second observation). the refusal census:
   - PS1001 'parameter rrkwargs needs an annotation' in dateutil/rrule.py -
     unannotated-parameter hard fences in a mature library
   - PS3098 annotationlib optional-import fallback notes
   - 160 PS2002 closed-table notes, 114 PS3099 decorator-erasure notes

## the census value

PS1001 needs-annotation is the statistically dominant hard fence for mature
python: large libraries written before the typing era carry unannotated
parameters throughout, and any usage cascade that pulls them toward native
analysis refuses the whole compile. this is the complement of the typevar leak
(#2514): typevar gates typed-modern-python, PS1001 gates untyped-legacy-python.
together they bracket the ecosystem - the native lane's type-completeness
requirement is the deepest structural fence the program has measured.

the oracle behavior is strong: guessit-powered media parsing and renaming works
fully offline. a compile that could emit would very likely pass behaviorally.

## fences

new census weight: PS1001 needs-annotation (hard, legacy-code class);
PS3098 import-fallback notes. confirmed: #2513 silent non-emission is not
pipx-specific - it fires for mnamer too.
