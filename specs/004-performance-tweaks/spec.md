# Feature Specification: Performance Tweaks

**Feature Branch**: n/a (retroactive spec of existing behaviour)

**Created**: 2026-11-18

**Status**: Implemented

**Input**: Retroactive spec for `cleanmytv tweak` as it exists in v0.1.0.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Make the UI feel faster (Priority: P1)

The user applies named tweaks, such as shorter animations, to make the TV feel faster after
cleaning.

**Why this priority**: The quickest way for the user to notice a difference.

**Independent Test**: On a fake device, `tweak animations` sets the three animation scales to
0.5, and `--revert` sets them back to 1.

**Acceptance Scenarios**:

1. **Given** no names or `--list`, **When** the user runs `tweak`, **Then** the available
   tweaks for the device's profile are listed with descriptions.
2. **Given** `tweak animations trim-cache optimize`, **When** it runs, **Then** each tweak's
   commands run in order with a line describing it.
3. **Given** `tweak animations --revert`, **When** it runs, **Then** the stock values are
   restored.
4. **Given** an unknown tweak name, **When** it runs, **Then** the tool lists the available
   tweaks and exits with code 1.

### Edge Cases

- `optimize` (recompiling apps) can take several minutes; each command may take up to 15
  minutes before timing out.
- `trim-cache` and `optimize` leave no setting behind, so `--revert` does nothing for them.
- Brand profiles can add tweaks or replace generic ones with the same name.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Tweaks MUST come from the device's merged profile.
- **FR-002**: The generic profile MUST provide `animations` (window, transition and animator
  scales 0.5, reverted to 1), `trim-cache` (clear all app caches) and `optimize` (run the
  background recompile job).
- **FR-003**: Tweaks that change a setting MUST have revert commands (Constitution I).
- **FR-004**: An unknown name MUST be rejected before any command runs for it.

### Key Entities

- **Tweak**: name, description, apply commands, revert commands.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every tweak that changes a setting can be reverted with one command.
- **SC-002**: The user can see every available tweak without reading the code.

## Assumptions

- Animation scale 0.5 is a good default; making it configurable is out of scope.
