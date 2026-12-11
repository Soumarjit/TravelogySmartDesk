# Travelogy SmartDesk

## Version 2.0 — Release

### Application and interface
- Updated application branding and version metadata to v2.0.
- Improved Dashboard layout and Recent Changes activity feed.
- Improved Knowledge Centre category, template and search-result handling.
- Fixed duplicate template display issues.
- Improved Recent and Favourite item selection and navigation behaviour.
- Updated Help & Shortcuts documentation.
- Removed the retired Agent Workspace utility.

### Administration and cloud integration
- Added cloud-backed category and remark management.
- Improved cloud snapshot synchronization and reconciliation.
- Fixed stale cloud category mappings after category deletion.
- Improved category and remark synchronization consistency.
- Retained Recent Changes and Audit History functionality.

### Utilities and data management
- Improved Date & Time Difference output.
- Improved database backup service; additional restore scenario validation remains pending.
- Added and verified database health reporting in Settings.

### Release and validation
- Updated Windows executable metadata to version 2.0.
- Updated installer configuration and release output.
- Successfully built and manually tested the v2.0 executable.
- Successfully tested installation and uninstallation using a separate release-test installer.
- Verified that the existing v1.1 installation and user data were preserved.
- Backend automated tests: 58 passed.
- Desktop smoke test: 1 passed.
- Backup service tests: 5 passed.

### Known limitations and deferred work
- Performance benchmarking and update-notification functionality remain outside this release validation.
- Additional audit failure-scenario and date/time edge-case tests remain deferred.
- Unauthenticated internal synchronization endpoints remain an accepted, deferred security risk.

---

## Version 1.1

### Features
- Knowledge Centre
- Live Search
- Preview Panel
- Copy Templates
- Recent History
- Favourites
- Clipboard History
- Utilities
- Dashboard Analytics
- Backup System
- Custom Icon
- EXE Release

### Improvements
- Database Rebuild Tool
- Database Backup System
- Database Restore System
- Improved Admin Panel
- Improved Database Recovery
- Global Search by Keywords
- Keyboard Shortcuts
- Faster Tab Switching
- Improved Stability