## Installer
- Follow the target platform's native install, permission, signing and uninstall mechanisms; do not apply Windows wizard/path rules to macOS, Linux or mobile. Package actual architectures without unused runtimes.
- Verify clean install, in-place upgrade, running old instance, cancellation, insufficient permissions/space, invalid path and uninstall. Preserve user data, settings and language on upgrade; stop work safely before replacing files; retain a recoverable old version on failure and do not delete user data by default on uninstall.
- Match installer/app version, branding and supported architectures; show progress and clear errors; never mark untested installers as formally usable.
