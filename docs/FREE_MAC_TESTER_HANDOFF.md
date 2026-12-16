# Sorrelgate — first Ventura pilot

**Internal only.** The manual workflow targets macOS Ventura 13.0 or newer on Intel (x86_64) and Apple Silicon (arm64). The first pilot on **13.7.8 is pending**. See [ADR-029](DECISIONS.md) and [current evidence](STATUS.md).

## Prepare the handoff

- Use the prebuilt universal Beta 0.1.2 Release app. Require a successful build, package checks, and source and binary scans for the same revision. If the artifact has expired, rebuild and verify it.
- Provide only the inner `Sorrelgate-0.1.2-Ventura-Standalone-Mac-Test.zip`. Keep this document, developer paths, source, repository and CI links, account names and revision IDs internal. Retire all Debug handoffs and earlier betas.
- The kit has no Developer ID signature or Apple notarization. Keep the pilot free. No desktop assistant, source checkout, Terminal, Xcode or other development tools are needed on the tester’s Mac.

## Observe the pilot

1. Have the tester use Finder and the enclosed `START HERE.txt`. Record the actual macOS version, processor, app version and any launch warning. Only the owner may approve an app-specific exception for a trusted copy. Stop on a damage or malware warning or if macOS still blocks launch. Keep security protections and quarantine metadata intact.
2. Use only the three fictional PDFs. Create an Accepted Offer, check the 12 starter tasks, import the PDFs and preview the originals. In Review, compare proposed prices and dates against their source pages and record a decision.
3. Link a document to a task, mark the task complete, export to a fresh folder and inspect the copies, checklist and manifest. Quit and reopen to check persistence.
4. Record each outcome in `TEST RESULTS.txt`. Keep client information out of all reports. A launch on a newer macOS version leaves Ventura usability and Finder permissions unverified.

Commercial distribution remains blocked pending the [release gates](RELEASE_AND_SUPPORT.md).
