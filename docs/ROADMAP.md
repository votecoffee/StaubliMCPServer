# Workbench roadmap

Updated 2026-12-05. These are planned capabilities, not implemented commands.
The current release remains the standalone Python GUI/CLI and saved-source skill
described in [the command guide](CLI.md). No MCP server is planned in this phase.

## Reference and design direction

[UnderAutomation's agent-skill approach](https://underautomation.com/staubli/documentation/ai-skills)
ties language-specific guidance, API references and troubleshooting to an SDK
version. We propose the same version discipline for our own service catalog and
skill. Its published skill license does not grant an SDK license.

[Its SOAP overview](https://underautomation.com/staubli/documentation/soap-overview)
describes CS8/CS9 controller services used by SRS, covering robot metadata,
positions, kinematics, I/O and VAL3 execution state/control. This motivates a
controller adapter alongside our experimental CS9 web reads. It does not establish
an API for SRS desktop automation or native compilation; that remains separate work.

The following phases and acceptance requirements are our proposed design, not
claims that UnderAutomation supplies this workbench or that integration is proven.

## Delivery phases

| Phase | Deliverable | Tracking |
|---|---|---|
| A: source and guidance | Reviewed local VAL3 edits, native validation qualification, version-matched skill/reference packaging | [#1](https://github.com/votecoffee/StaubliMCPServer/issues/1), [#2](https://github.com/votecoffee/StaubliMCPServer/issues/2), [#4](https://github.com/votecoffee/StaubliMCPServer/issues/4) |
| B: controller reads | Profiled SOAP adapter and kinematics queries, first on an isolated emulator | [#5](https://github.com/votecoffee/StaubliMCPServer/issues/5) |
| C: diagnostics | Qualified web/SOAP schemas, bounded watches and recordings | [#3](https://github.com/votecoffee/StaubliMCPServer/issues/3) |
| D: deferred changes | Reviewed controller changes and motion workflow design; later implementation requires separate scope | [#6](https://github.com/votecoffee/StaubliMCPServer/issues/6) |

Phase A's native compiler work is an independent track; it does not block offline
guidance or protocol design. Phase C's SOAP recordings depend on qualified Phase B
reads. Phase D depends on read qualification and a separate implementation decision.
These are delivery groups, not dated commitments or completed GitHub milestones.

## Version-matched agent guidance

- Generate operation signatures and effects from the maintained registry. Keep
  focused reference files discoverable from the skill instead of copying manuals.
- Record workbench, provider and reference versions/hashes. Flag mismatches before
  producing provider-specific code; never invent an unavailable operation/member.
- Keep Python guidance primary. Add C# guidance only if a .NET provider is selected;
  do not translate naming conventions by guesswork.
- Cover capability selection, structured errors and recovery boundaries with
  offline-tested examples. Skill installation must not silently install an SDK.

Completion: generated references match the catalog, examples validate offline,
and missing/mismatched providers produce actionable diagnostics without a connection.

## Profiled SOAP reads and kinematics

Proposed service families, exposed through the same GUI/CLI operation registry:

| Family | Planned result |
|---|---|
| Controller/robot inventory | Identity, software/options where available, selected arm, model/geometry parameters and axis limits |
| Position | Joint and Cartesian snapshots with explicit arm, tool and frame metadata |
| I/O inspection | Catalog and read values with identifiers, types and timestamps |
| VAL3 inspection | Application/task inventory and current state; distinguish installed files from executing state |
| Kinematics | Forward/inverse queries, solution/configuration metadata and errors, without commanding motion |

Provider selection is open: evaluate a documented direct SOAP adapter against an
optional licensed SDK. Confirm protocol access, package redistribution, prerequisites,
supported controller revisions and dependency costs before choosing. Offline tools
and the GUI must work without that optional provider. Do not load internal SRS DLLs.

Use explicit emulator or physical-controller profiles, secret references, reliable
disconnect and a selected robot identity. UnderAutomation documents a `.controller`
file route for emulator connections in [its connection guide](https://underautomation.com/staubli/documentation/connect);
qualify that route rather than inferring a session from an arbitrary loopback port.
Report authentication, permission, expired-session and invalid-arm failures distinctly.

[Its position guide](https://underautomation.com/staubli/documentation/soap-position)
uses meters for Cartesian translation and radians for orientation. Preserve raw
values and documented conventions; qualify each joint's unit and type, especially
the TS2 prismatic axis, before conversions. Do not reuse web-adapter unit assumptions.

Completion: failure-path and multiple-arm tests pass offline, followed by
source/version-bound SRS emulator receipts. Physical-controller acceptance is separate.
SOAP success does not establish native SRS compilation or robot dynamic-model accuracy.

## Diagnostics and deferred controller changes

Diagnostics should bound sample counts, elapsed time and storage; support cancellation
and retain partial results. Record timestamps, latency, dropped samples and completeness.
Choose polling intervals from measured request cost on the selected target; combine
compatible reads where useful. Do not present polling as deterministic real-time data.

Later design may cover I/O writes, application/task lifecycle, then arm power and
joint/linear/circular motion with stop/restart handling. These remain deferred and
disabled by default. Define operation-specific authorization, controller prerequisites,
review plans, target/precondition revalidation, readback and ambiguous-outcome receipts.
Never automatically replay an uncertain mutation or restart motion after reconnecting.
Network stop handling must not claim emergency-stop guarantees. Emulator demonstrations
and physical-controller qualification are separate gates.

This roadmap update installs no external skill/SDK, changes no controller settings,
starts no application/task and performs no robot or simulator operation.
