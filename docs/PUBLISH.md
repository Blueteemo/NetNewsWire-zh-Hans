# Before publishing

- Run `python3 scripts/verify_resources.py` and compare the frozen runtime files against the Mac-tested pack.
- Confirm repository name, MIT notices and credits. Do not upload the installed app, signed binaries, private entitlements, local account data or raw reports containing home paths.
- Add actual anonymized UI screenshots from the Mac if available.
- Release only the resource ZIP after validation. The signing/installation workflow is not part of this candidate. Review and test it before adding a public installer.
- Create tag `v7.3.1-zh.1`, publish a resource-only release, and attach the original tested resource ZIP. If using the candidate notes, remove the candidate label only after approval.
- Verify the public link. Then adapt the draft in UPSTREAM.md and post on existing issue #5463. Discuss via upstream forum Work category before PR.
