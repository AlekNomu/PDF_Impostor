# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project
uses [Semantic Versioning](https://semver.org/).

## [2.0.0] - 2026-12-03

This release fixes the page placement of every advanced option, so imposed sheets now line up
correctly once folded and trimmed. It is also the first release to ship ready-to-use Windows
builds.

### Downloads

| File | What it is |
|---|---|
| `PDF-Impostor-2.0.0.exe` | Single file: download and run it. Starts a bit more slowly. |
| `PDF-Impostor-2.0.0-windows.zip` | Folder version: unzip it and run `PDF Impostor.exe`. Starts faster. |
| `SHA256SUMS.txt` | Checksums for checking the downloads. |

Python is not required. Windows SmartScreen may warn about an unknown publisher because the
executable is not signed: click *More info*, then *Run anyway*.

### Fixed

- **Creep compensation** moved the inner sheets *away* from the spine, which made creep worse
  instead of cancelling it. It now moves them towards the spine.
- **Creep compensation** used a different offset for the front and the back of the same sheet,
  and restarted from zero halfway through a booklet. The offset now depends only on how deep
  the sheet sits in its signature.
- **Inside offset** shifted only one of the two pages on each sheet. It now pushes both pages
  away from the fold by the same amount.
- **Zoom** below 100 % left the gap next to the fold on one page and at the outer edge on the
  other. Zoomed pages are now centred in their half of the sheet.

### Changed

- The progress bar stays hidden until an imposition is running, and the *Imposer le PDF*
  (Impose PDF) button is larger.

### Documentation

- README rewritten in English, with screenshots and illustrated explanations of
  signatures, duplex modes, creep and the other advanced options.

### Development

- GitHub Actions runs the tests on Windows and Linux with Python 3.10 and 3.13, for every pull
  request.
- A Release workflow builds the Windows executable for each pull request to `main` and publishes
  a GitHub release when the version in `pyproject.toml` changes.
- New regression tests cover each of the fixes above.
- Code clean-up: named constants instead of magic numbers in the GUI, narrower exception
  handling in the configuration code, and imports moved to the top of modules.

**Full changelog**: https://github.com/AlekNomu/PDF_Impostor/compare/v1.0.0...v2.0.0

## [1.0.0] - 2026-03-15

First version: 2-up imposition with adjustable signatures, three duplex modes, preview,
advanced options (zoom, inside offset, creep compensation, printer centring), profiles,
command-line mode and Windows build script.

[2.0.0]: https://github.com/AlekNomu/PDF_Impostor/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/AlekNomu/PDF_Impostor/releases/tag/v1.0.0
