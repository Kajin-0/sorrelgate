// LaunchServices smoke test for a specific build. No UI automation privileges.
import AppKit

func fail(_ reason: String) -> Never {
    fputs("MAC_LAUNCH_SMOKE_FAIL: \(reason)\n", stderr)
    exit(1)
}

let target = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
    .resolvingSymlinksInPath()
let config = NSWorkspace.OpenConfiguration()
config.createsNewApplicationInstance = true
config.allowsRunningApplicationSubstitution = false
config.promptsUserIfNeeded = false
config.addsToRecentItems = false
let bundleID = "com.sorrelgate.app"
let existing = NSRunningApplication.runningApplications(withBundleIdentifier: bundleID)
    .map(\.processIdentifier)
DispatchQueue.main.asyncAfter(deadline: .now() + 40) { fail("launch timed out") }

let app: NSRunningApplication
do {
    app = try await NSWorkspace.shared.openApplication(at: target, configuration: config)
} catch {
    fail(error.localizedDescription)
}
guard !existing.contains(app.processIdentifier), app.processIdentifier > 0,
      app.bundleIdentifier == bundleID,
      app.bundleURL?.resolvingSymlinksInPath().path == target.path else {
    fail("LaunchServices did not start the requested copy")
}
#if arch(arm64)
let expectedCPU = Int(CPU_TYPE_ARM64)
#elseif arch(x86_64)
let expectedCPU = Int(CPU_TYPE_X86_64)
#endif
for _ in 0..<100 {
    if app.isFinishedLaunching || app.isTerminated { break }
    try await Task.sleep(nanoseconds: 200_000_000)
}
try await Task.sleep(nanoseconds: 5_000_000_000)
let launched = app.isFinishedLaunching && !app.isTerminated
let native = app.executableArchitecture == expectedCPU
// Only the instance returned above is ours to close.
if !app.isTerminated {
    app.terminate()
    for _ in 0..<40 {
        if app.isTerminated { break }
        try await Task.sleep(nanoseconds: 100_000_000)
    }
    if !app.isTerminated { fail("test instance did not quit") }
}
guard launched, native else { fail("app exited, stalled, or launched with the wrong CPU") }
print("MAC_LAUNCH_SMOKE_PASS: \(target.lastPathComponent) pid=\(app.processIdentifier) cpu=\(expectedCPU) finished launch, survived 5s and quit")
