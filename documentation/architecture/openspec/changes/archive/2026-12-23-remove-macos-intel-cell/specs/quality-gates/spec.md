## MODIFIED Requirements

### Requirement: Selected OS and CPU pairs are real jobs

Operating system and CPU architecture MUST be separate answers. Linux and macOS, and both x86-64 and arm64, MUST be selected by default. Windows MUST default off. The workflow matrix MUST be the cartesian product of the selected values minus the pairs listed in the `platform_exclusions` answer (default excludes the macOS x86-64 pair, so macOS cells exist only for arm64 unless a project explicitly removes that exclusion). The initializer MUST emit only selected, nonexcluded pairs, MUST fail visibly with migration guidance when a selected operating system would emit no cells or when no platform would be emitted, and tester and releaser MUST consume those outputs. The shared tester MUST continue to accept the legacy macOS x86-64 tuple so unchanged `gha-1` consumers keep validating; removing it from the allowlist is a separately promoted major change. The template MUST render initializer, tester, and releaser workflows; the releaser MUST publish to crates.io only when publication is enabled. Release build, test, and package gates MUST run in each emitted cell; publication MUST be a single non-matrix publish job that depends on the success of the entire matrix and MUST be rendered only when publication is enabled. When Windows is selected, a Windows cell MUST exist for each selected, nonexcluded CPU architecture and for no other. Each emitted pair MUST run its applicable build, test, and mandatory quality gates; a platform-specific hook MAY be scoped out only where it is genuinely inapplicable; an unsupported mandatory step MUST fail visibly; and the template MUST NOT emit a pair and then exclude it from those gates.

#### Scenario: Default platforms

- **WHEN** a consumer accepts default platform answers
- **THEN** the matrix contains Linux on both x86-64 and arm64 and macOS on arm64 only, and contains no Windows job

#### Scenario: Windows selected with both CPUs

- **WHEN** a consumer selects Windows and both x86-64 and arm64 with the default `platform_exclusions`
- **THEN** the matrix adds Windows x86-64 and Windows arm64 as jobs that run the mandatory gates

#### Scenario: Windows selected with x86-64 only

- **WHEN** a consumer selects Windows and only x86-64 with the default `platform_exclusions` (macOS not selected)
- **THEN** the matrix contains a Windows x86-64 job running the mandatory gates and no Windows arm64 job, and no initializer rejection fires

#### Scenario: Mandatory gate has no equivalent

- **WHEN** an emitted OS and CPU pair has no equivalent for a mandatory gate
- **THEN** that gate fails the job and is not skipped

#### Scenario: macOS selected with both CPUs

- **WHEN** a consumer selects macOS and both x86-64 and arm64 with the default `platform_exclusions`
- **THEN** the matrix contains a macOS arm64 job and no macOS x86-64 job, while Linux and Windows x86-64 selection is unchanged

#### Scenario: macOS selected with x86-64 only

- **WHEN** a consumer selects macOS and only x86-64 with the default `platform_exclusions`
- **THEN** the initializer fails visibly with migration guidance instead of silently emitting no macOS cell

#### Scenario: Default exclusion removed

- **WHEN** a consumer sets `platform_exclusions` to `[]` and selects macOS with both CPUs
- **THEN** the matrix contains macOS x86-64 and macOS arm64 jobs, validated by the unchanged shared tester tuple

#### Scenario: Custom non-macOS exclusion

- **WHEN** a consumer selects Windows and both x86-64 and arm64 with `platform_exclusions` set to `[macos:x86_64, windows:arm64]`
- **THEN** the matrix contains a Windows x86-64 job and no Windows arm64 job, with the mandatory gates on the emitted pairs
