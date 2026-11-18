# Feature Specification: Device Connection, Profile Detection and Scan

**Feature Branch**: n/a (retroactive spec of existing behaviour)

**Created**: 2026-11-18

**Status**: Implemented

**Input**: Retroactive spec for `cleanmytv connect`, automatic profile detection and
`cleanmytv scan` as they exist in v0.1.0.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Connect to the TV over the network (Priority: P1)

A user with network debugging enabled on the TV connects to it from their computer by IP
address, without a USB cable.

**Why this priority**: Every other command needs a connected device.

**Independent Test**: Run `cleanmytv connect <ip>` against a TV with network debugging on;
the TV shows an authorization prompt, and once accepted the device shows up as connected.

**Acceptance Scenarios**:

1. **Given** a TV on the network with debugging enabled, **When** the user runs
   `connect 192.168.1.50`, **Then** the tool connects on port 5555 and tells the user to accept
   the prompt on the TV.
2. **Given** an address with an explicit port (`192.168.1.50:5556`), **When** the user connects,
   **Then** that port is used.
3. **Given** the TV is unreachable or refuses, **When** the user connects, **Then** the tool
   prints the adb error and exits with code 1.

---

### User Story 2 - Automatic brand profile (Priority: P1)

When any device command runs, the tool reads the TV's manufacturer, brand and model and picks
the right profile: generic Android TV plus the matching brand profile if there is one.

**Why this priority**: The bloat lists and protected packages depend on the brand; picking the
wrong profile means missing bloat or, worse, missing protections.

**Independent Test**: With a fake device reporting manufacturer "Xiaomi", the profile name
includes `xiaomi`; with "Sony", it is the generic `android-tv` profile.

**Acceptance Scenarios**:

1. **Given** a Xiaomi Mi TV / Mi Box (manufacturer, brand or model contains xiaomi, mitv,
   mibox or "mi box"), **When** any device command runs, **Then** the profile is
   generic + Xiaomi and its name is printed with the device details.
2. **Given** a brand with no profile, **When** a device command runs, **Then** only the generic
   Android TV profile is used.
3. **Given** `--profile xiaomi` or `--profile generic`, **When** a device command runs, **Then**
   detection is skipped and that profile is used; an unknown name is an error listing the
   available ones.

---

### User Story 3 - See what bloat the TV has (Priority: P1)

Before removing anything, the user runs `scan` to see which known bloat is installed, what was
already removed, and which brand packages the tool doesn't know about yet.

**Why this priority**: Package names change between models and firmwares; scan is how the user
(and contributors) check the lists against a real TV.

**Independent Test**: With a fake device holding a mix of known bloat, protected packages and an
unknown `com.mitv.*` package, scan reports each in the right group.

**Acceptance Scenarios**:

1. **Given** known bloat installed for the user, **When** the user runs `scan`, **Then** each
   entry is listed with its level, package, description and an "unverified" mark if
   `verified=False`, sorted by level.
2. **Given** known bloat that is on the system but already removed for the user or disabled,
   **When** the user scans, **Then** it is listed as already removed.
3. **Given** installed packages starting with the brand's prefixes (e.g. `com.mitv.`) that are
   neither in the bloat list nor protected, **When** the user scans, **Then** they are listed
   for review and the user is told they can add them with `--include`.
4. **Given** a protected brand package (e.g. `com.xiaomi.mitv.tvplayer`), **When** the user
   scans, **Then** it is not listed as unknown.

### Edge Cases

- `adb` is not installed: the tool says so, links to platform-tools, and exits with code 1.
- Several devices are connected: the user picks one with `-s/--serial`; `--host` connects first.
- The generic profile has no brand prefixes, so scan lists no unknown packages on brands
  without a profile.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The tool MUST connect over network ADB to `host` or `host:port`, defaulting to
  port 5555, and treat any output without "connected", or with "unable"/"failed", as an error.
- **FR-002**: Device commands MUST read `ro.product.manufacturer`, `ro.product.brand`,
  `ro.product.model` and `ro.build.version.release`, and print the device and profile name.
- **FR-003**: The resulting profile MUST always be the generic Android TV profile, merged with
  the first registered brand profile that matches the device, or with the one forced by
  `--profile`.
- **FR-004**: When merging, the brand's bloat entries and tweaks MUST replace generic ones with
  the same package/name; protected packages and brand prefixes MUST be combined.
- **FR-005**: `scan` MUST report three groups: known bloat that is active for the user, known
  bloat already removed or disabled, and unknown packages with the brand's prefixes that are
  not protected.
- **FR-006**: `scan` MUST NOT change anything on the device.

### Key Entities

- **Device properties**: manufacturer, brand, model, Android version read from the TV.
- **Profile**: name, bloat list, brand package prefixes, protected packages, tweaks; generic
  and brand profiles merge into one.
- **Bloat entry**: package, description, level (safe/moderate/advanced), removal method
  (uninstall/disable), launcher flag, verified flag.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can go from a TV with network debugging enabled to a full scan report
  with two commands (`connect`, `scan`).
- **SC-002**: On a supported brand, the profile is detected with no flags in 100% of runs.
- **SC-003**: Every unknown brand package on the TV appears in the scan report, so lists can
  be extended from real devices.

## Assumptions

- The user has enabled developer options and network/USB debugging on the TV and accepts the
  authorization prompt.
- The computer and TV are on the same network.
- Brand detection from product properties is good enough; profiles needing finer detection
  (by firmware) are out of scope.
