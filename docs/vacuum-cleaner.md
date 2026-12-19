# Vacuum Cleaner

Vacuum Cleaner is the InntegerOS storage-maintenance application for log discovery and, in later releases, carefully controlled cleanup.

## 0.1.0 scope

- Native Tkinter desktop GUI using the existing InntegerOS violet/cyan visual language.
- Read-only scan of system and user log locations.
- Configurable size threshold (default: 250 MiB).
- Detect common log, rotated, compressed, and systemd journal file names.
- Skip symbolic links and count inaccessible paths.
- Display findings by size and export them to CSV.
- No privilege escalation and no filesystem modifications.

## Safety boundaries

The scanner does not infer that a large file is safe to remove. A large active log may be important to a running service, and systemd journals should be managed through journalctl rather than direct file deletion.

Future remediation work must use explicit target categories, preview exact actions, require user confirmation, preserve active logs, use supported system tools for managed data, and keep an audit history. Automatic cleanup is out of scope until those controls exist.

## Planned development

1. **0.1:** read-only log scanner and CSV export.
2. **0.2:** richer inventory for journals and application caches, with clear ownership and safety classifications.
3. **0.3:** cleanup previews and confirmation flow for narrowly defined safe targets.
4. **0.4:** history, settings, and optional scheduling after safe cleanup is validated.
5. **Later:** packaging and Control Center integration.
