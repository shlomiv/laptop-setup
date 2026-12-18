import Cocoa

final class AppDelegate: NSObject, NSApplicationDelegate {
    @objc func handleURL(_ event: NSAppleEventDescriptor, withReply reply: NSAppleEventDescriptor) {
        guard let raw = event.paramDescriptor(forKeyword: AEKeyword(keyDirectObject))?.stringValue,
              let url = URLComponents(string: raw),
              url.scheme == "codex-at", url.host == "file", url.path.hasPrefix("/") else {
            NSLog("CodexAt: rejected malformed URL")
            NSApplication.shared.terminate(nil)
            return
        }
        let task = Process()
        task.executableURL = URL(fileURLWithPath: "/Users/shlomi/bin/codex-at-open")
        task.arguments = [raw]
        do {
            try task.run()
            task.waitUntilExit()
            if task.terminationStatus != 0 {
                NSLog("CodexAt: opener exited with %d", task.terminationStatus)
            }
        } catch {
            NSLog("CodexAt: could not launch opener: %@", String(describing: error))
        }
        NSApplication.shared.terminate(nil)
    }
}

let app = NSApplication.shared
let delegate = AppDelegate()
app.delegate = delegate
// Register before the event loop starts so the first open-URL Apple Event is not lost.
NSAppleEventManager.shared().setEventHandler(
    delegate,
    andSelector: #selector(AppDelegate.handleURL(_:withReply:)),
    forEventClass: AEEventClass(kInternetEventClass),
    andEventID: AEEventID(kAEGetURL)
)
app.run()
