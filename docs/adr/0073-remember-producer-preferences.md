# 0073. Remember creative preferences for later drafts

**Accepted · 2026-12-07**

A producer can explicitly save a preference from the full-draft reader, including one based on a saved passage note. Choosing a current draft, accepting wording or commissioning a rewrite never creates a preference on its own.

- The source draft identifies where the producer first recorded the preference. Promoting a saved passage note retains its ID and its link to the exact source selection. The producer can add example wording, mark it as something to follow or avoid, and explain why.
- A preference can apply across one project or only to its source manuscript and descendants. A scene restriction or exception uses the stable scene ID. Moving a scene preserves the exception. Removing the scene does not transfer its exception to the scene that takes its place. A replacement in an excepted scene also replaces the original example.
- Each change, including retirement or restoration, appends a version to the existing SQLite workflow event history. Saving checks the expected version inside a transaction. No table migration is needed. Retired entries are inspectable and stop applying to future commissions.
- A rewrite freezes the applicable records at submission. Production under a revisited blueprint freezes them when its production run starts. Resuming either run uses its original snapshot. The reader distinguishes the versions used for a completed draft from the current preferences. Human copyedits make no writer assignment.
- Each writer and reviewer receives only the direction for the scene in hand. Current explicit direction and protected wording take precedence. Among overlapping saved preferences the latest change takes precedence. These craft notes do not become hard acceptance gates. A project can keep six active preferences. Text and examples have length limits, and calls use the existing model profile and budget. Selecting an example never asks the model to copy it verbatim.
- The feature uses the interactive rewrite and blueprint branch paths. An ordinary first production and unpersonalized benchmark keep their original inputs. No project inherits another project's preferences.
