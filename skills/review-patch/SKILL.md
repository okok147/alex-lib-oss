---
name: review-patch
description: Review a patch for regressions and missing tests.
---
Trace the changed branch with one ordinary input and one boundary input.
Compare the old and new outputs against the documented contract.
For each regression, report the smallest input, expected result, observed
result and a test that fails before the fix. Mark untested paths explicitly.
