# NeonDock backup CI

This branch runs the existing Build IPA workflow on standard GitHub-hosted Xcode 27 runners. It is separate from the Codemagic staging branch and is not merged into main.

The build only uses sources and dependencies already referenced by the project. Do not add a Windows game archive, user artwork, provisioning material, or credentials. A successful artifact is a source-only test IPA, not the finished private package. It does not confirm gameplay or gesture behavior on the iPad.
