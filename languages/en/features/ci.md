## Local-first CI
- Before a formal release, default to local native or equivalent target-appropriate automated checks, tests, builds, packaging and verification. Record reproducible commands, results, target commit, artifact hashes and environment; never pass older artifacts off as the current commit.
- When local target builds or checks are unavailable, use GitHub Actions or another authorized CI to fill the gap; respect branch protection and required cloud gates, never bypass them with local success.
- After all applicable checks pass and release is authorized, upload real artifacts directly to GitHub Releases or the chosen trusted channel. On failure preserve evidence and stop the affected release; reuse verified unchanged artifacts.
