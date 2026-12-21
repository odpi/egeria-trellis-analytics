# Changelog

## 0.9.0

The reader seam gains one read. A new member of a runtime-checkable Protocol widens the contract an implementation
must meet, so this is a minor release: a consumer pinned `>=0.8,<0.9` never sees it.

- **`OdsRead.open_data_facts(slug)`**: what the host holds about one open dataset: the publisher's stated facts (its
  period, place, cadence and licence), the newest profile with each column's scope facts, and the stored result of each
  open data analysis that has run on it. Facts only, never the data's rows, and no portal call. It lets a step about
  open data run on one dataset or on a list of them from what is already stored.

## 0.8.0

The reader seam gains one read. A new member of a runtime-checkable Protocol widens the contract an implementation
must meet, so this is a minor release: a consumer pinned `>=0.7,<0.8` never sees it.

- **`OdsRead.filesystem_mount(slug, run_id="")`**: what kind of mount a file system's walk read (network with its
  family, local, unknown, or not recorded) and where that fact comes from (the walk's own record, the file system's
  stored mount as of when it was seen, or a person's declaration). Names only: never a server, share or path. Steps
  whose values a network mount fakes (access times on `fs_activity`, owners and modes on `fs_permissions`) use it to
  say "not measured on an SMB mount: <why>" instead of counting the mount's values as the files'.

## 0.7.0

The reader seam gains one read. A new member of a runtime-checkable Protocol widens the contract an implementation
must meet, so this is a minor release: a consumer pinned `>=0.6,<0.7` never sees it.

- **`OdsRead.layout_profile_dirs()`**: the folders of the host's own layout profiles, `[]` when it has none. It is the
  one read on the seam that is not a registry read: the host answers it from its own settings (Resource Explorer's
  `layout.profiles_dir`), so the `fs_layout_conformance` step can run a profile the owner keeps in that folder without
  reading the environment itself.

## 0.6.1

A patch release: no API change. Egeria 6.4 builds may return element GUIDs with a type-name prefix
(`<TypeName>-<uuid>`, for example `FileFolder-<uuid>`).

- **`EgeriaPackReader.get_subject`** reads a prefixed GUID by GUID, passing it exactly as given. It was taken for
  a name, so a real element read as absent.
- **`answer_scoring`** extracts a GUID with its prefix and compares GUIDs by their uuid part, so a prefixed GUID in
  the pack and the same element cited in the answer, with or without the prefix, count as cited and not as
  fabricated. `cited_guids`, `fabricated.guids` and `guids_in` show the form written, one per element. For plain
  GUIDs every result is unchanged.

## 0.6.0

The reader seam gains one read. A new member of a runtime-checkable Protocol widens the contract an implementation
must meet, so this is a minor release: a consumer pinned `>=0.5,<0.6` never sees it.

- **`OdsRead.filesystem_delta_logs(slug, walk_run_id)`**: the Delta Lake commit logs the newest data-file profile run
  of one walk replayed, as counts (`live`, `retired`, `outside`, `uncommitted`, `as_found`, per table and in total) and
  the reasons a log was not read. `fs_layout_signals` uses it to count a Delta table's parts as its log holds them.

## 0.5.0

The reader seam gains one read (TR-114). A new member of a runtime-checkable Protocol is a widening of the contract an
implementation must meet, so this is a minor release, not 0.4.x: a consumer pinned `>=0.4,<0.5` never sees it.

- **`OdsRead.filesystem_own_reads(slug, since="")`**: the runs in which Resource Explorer itself opened a file system's
  files after the walk (data-file profiles, narrative files, data-class matches), as `{step, surveyed_at, started_at}`.
  `fs_activity` uses it to count accesses at or after Resource Explorer's first read apart from a person's reads.

## 0.4.0

Declared shapes, the routine declaration, and the first renderer (BRIEF RS-W2-1b, library part; owner decisions D2, D4).
Additive: every 0.3.1 declaration loads unchanged, and the 0.3.1 compat API (`TableDeclaration.columns`,
`LegacyApiWarning`) is kept.

- **`Declaration.out`** (optional): what the result is, field by field: a registered shape's name, an inline `Shape`, or
  a list of `Field`s. When declared, each field a measure names (`value_field`, `as_of`, `basis.denominator_field`,
  `completeness_field`; the first part of a dotted path, `run.` excepted) must be a field of `out`. `out_fields()`,
  `out_field(name)`.
- **`trellis_analytics.routine`** (new): `RoutineDeclaration`, the routine-declaration schema pyegeria mirrors (D2):
  `name`, `kind` (producer | processor | routine | step), `description`, `version`, `source`, `family`, `tags`,
  `generic`, `binding_note`, `inputs` (role words `egeria_client:<Class>`, `reader:<name>`, `viewer`, `subject`),
  `params` (`ParamDeclaration`: name, type, default | required, category content | shape | performance, description),
  `constants`, `in` (a processor's input shape), `declaration` (results, including `out`), `pushdown`, `tile_safe`
  (`TileSafety`: safe, cap, reason), `admission` (resource_types, test_only), `bindings` (`Binding`: python |
  egeria_query | sql | step, target), `annotation_type`. `routine_declaration(manifest)` reads any manifest or pyegeria
  `AnalyticFunctionSpec` as one. `ReaderDeclaration`: a reader's reads, each a registered shape or a field type.
- **Field types:** `object` (a JSON object the shape does not describe further) and `map<string,list<T>>`.
- **`MeasureDeclaration.population`** (`viewer` | `repository` | empty) and **`Field.description`**, so pyegeria's mirrored
  declarations (W2-1a) load here unchanged.
- **Reader shapes** (`trellis_analytics.readers.shapes`): `CommitProof`, `CatalogueScopeEvent`, `NodeSet`,
  `NodeSetSchema`, and `READERS` for `ods` and `catalogue_scope`: the four reads `curation_coverage` makes. The other
  nine ODS reads are not declared yet (`READERS["ods"].undeclared(ODS_READS)` names them).
- **Every registry entry this package ships is declared:** `curation_coverage` (measure; out `CoverageResult`),
  `context_pack` (list; out `ContextPack`), `curation_coverage_tile` (measure). `manifests.ROUTINES` holds each as a
  `RoutineDeclaration`. `RoutineManifest.declaration` is now the library's `Declaration`, as on a step.
- **`CoverageResult`** gains two fields, `published_schemas` and `not_yet_schemas` (the tile's two numbers, which the
  measures name). Both are `None` when the result has no counts; `to_dict()` carries them.
- **`trellis_analytics.render.kpi_tile`** (new): the KPI tile rendered from a routine's declaration and its result,
  format `KPI`. Byte-identical to the 0.3.1 hand-built tile in every state (tested against a frozen copy of the 0.3.1
  builder).
- The registered function `curation_coverage_tile` now runs `portal.curation_coverage_kpi`. The report spec is
  unchanged. Through pyegeria's executor, an absent tile now carries the declared absence sentence instead of the
  generic one.
- **Deprecated:** calling `trellis_analytics.portal.curation_coverage_tile` by its Python name warns `LegacyApiWarning`
  and returns the same tile. It will be removed in 0.5. Call `curation_coverage_kpi`.

## 0.3.1

Compatibility fix: 0.3.0 removed the 0.2 table API its README said still loaded.

- `TableDeclaration.columns` returns, read-only and deprecated (`LegacyApiWarning`): 0.2-shaped columns (`name`, `type`,
  `unit`, `absence`, `states`, `key`) derived from `row_fields()`. Column types map back to the 0.2 names.
- A 0.2 `columns` list's per-column `absence` text is kept and read back as written (0.3.0 dropped it). In a 0.3 table it is
  `""`; `Declaration.table_columns()` fills a cell column's with the declaration's `not_measured` sentence.
- Word change: a state column's `measured_nothing` reads `nothing_found` (the 0.3 word).
- Not restored: `fields()` as a method (`fields` is the 0.3 list; use `fields_in_order()`), and `Field.absence` / `Field.states`.

## 0.3.0

See the README, "The vocabulary (0.3)".
