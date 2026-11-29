import AppKit
import Photos
import Foundation
import CryptoKit
import Darwin

// P0: no library mutation APIs, no internal database, no AI or external service.
// Photos permission has no read-only TCC level; this executable exposes reads only.
enum Failure: Error { case invalid, permission, budget, source, timeout, identity, replay }
let manager = FileManager.default
umask(0o077)
func auth() -> String {
    switch PHPhotoLibrary.authorizationStatus(for: .readWrite) {
    case .notDetermined: return "not_determined"
    case .restricted: return "restricted"
    case .denied: return "denied"
    case .authorized: return "authorized"
    case .limited: return "limited"
    @unknown default: return "unknown"
    }
}
func rootURL() throws -> URL {
    guard let path = Bundle.main.object(forInfoDictionaryKey: "SamanthaPhotoPilotRoot") as? String else { throw Failure.invalid }
    let root = URL(fileURLWithPath: path).standardizedFileURL
    guard root.path == root.resolvingSymlinksInPath().path else { throw Failure.invalid }
    return root
}
func safe(_ url: URL, root: URL) throws -> URL {
    let value = url.standardizedFileURL
    guard value.path.hasPrefix(root.path + "/"), value.path == value.resolvingSymlinksInPath().path else { throw Failure.invalid }
    return value
}
func integer(_ value: Any?, range: ClosedRange<Int>) throws -> Int {
    guard let number = value as? NSNumber, CFGetTypeID(number) != CFBooleanGetTypeID(),
          number.doubleValue == Double(number.intValue), range.contains(number.intValue) else { throw Failure.invalid }
    return number.intValue
}
func validate(_ value: [String: Any]) throws {
    guard (try integer(value["schema"], range: 1...1)) == 1,
          let id = value["request_id"] as? String, UUID(uuidString: id) != nil,
          let op = value["operation"] as? String else { throw Failure.invalid }
    let common: Set<String> = ["schema", "request_id", "operation"]
    let extra: Set<String>
    switch op {
    case "status", "authorize": extra = []
    case "search":
        extra = ["query", "limit"]
        guard let q = value["query"] as? String, !q.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
              q.count <= 200, !q.unicodeScalars.contains(where: { CharacterSet.controlCharacters.contains($0) }) else { throw Failure.invalid }
        _ = try integer(value["limit"], range: 1...100)
    case "sample":
        extra = ["limit", "start", "end"]
        _ = try integer(value["limit"], range: 1...100)
        let iso = ISO8601DateFormatter()
        guard let a = value["start"] as? String, let b = value["end"] as? String,
              let start = iso.date(from: a), let end = iso.date(from: b), end > start,
              end.timeIntervalSince(start) <= 366 * 86400 else { throw Failure.invalid }
    case "export":
        extra = ["asset_ids", "allow_cloud"]
        guard let ids = value["asset_ids"] as? [String], !ids.isEmpty, ids.count <= 20,
              Set(ids).count == ids.count, ids.allSatisfy({ !$0.isEmpty && $0.count <= 256 }),
              let v = value["allow_cloud"] as? NSNumber, CFGetTypeID(v) == CFBooleanGetTypeID() else { throw Failure.invalid }
    default: throw Failure.invalid
    }
    guard Set(value.keys) == common.union(extra) else { throw Failure.invalid }
}
func base(_ request: [String: Any]) -> [String: Any] {
    return ["schema": 1, "request_id": request["request_id"]!, "operation": request["operation"]!,
            "bundle_identifier": Bundle.main.bundleIdentifier ?? "unknown", "authorization": auth(),
            "library_writes": false, "observed_at": ISO8601DateFormatter().string(from: Date())]
}
func readObject(_ url: URL, root: URL) throws -> [String: Any] {
    _ = try safe(url, root: root)
    let data = try Data(contentsOf: url)
    guard data.count <= 1_000_000, let value = try JSONSerialization.jsonObject(with: data) as? [String: Any] else { throw Failure.invalid }
    return value
}
func write(_ value: [String: Any], to url: URL, root: URL, exclusive: Bool = false) throws {
    _ = try safe(url, root: root)
    let data = try JSONSerialization.data(withJSONObject: value, options: [.sortedKeys])
    try data.write(to: url, options: exclusive ? .withoutOverwriting : .atomic)
}
func ledger(_ root: URL) throws -> [String: Any] {
    let path = root.appendingPathComponent("ledger.json")
    if !manager.fileExists(atPath: path.path) { return ["seen": [String](), "exports": [String: String]()] }
    let value = try readObject(path, root: root)
    guard let seen = value["seen"] as? [String], seen.count <= 100, Set(seen).count == seen.count,
          let exports = value["exports"] as? [String: String], exports.count <= 20 else { throw Failure.budget }
    return value
}
func reserve(_ ids: [String], previous: [String]) throws -> [String] {
    let combined = Array(Set(previous).union(ids)).sorted()
    guard combined.count <= 100 else { throw Failure.budget }
    return combined
}
func four(_ s: String) -> UInt32 { return s.utf8.reduce(0) { ($0 << 8) | UInt32($1) } }
// Query is an AppleEvent parameter, never interpolated into executable source.
let searchSource = """
on lookup(q, maximum)
    tell application id "com.apple.Photos"
        set foundItems to search for q
        set foundIDs to {}
        repeat with i from 1 to (count foundItems)
            if i > maximum then exit repeat
            set end of foundIDs to id of item i of foundItems
        end repeat
        return foundIDs
    end tell
end lookup
"""
func searchIDs(_ query: String, limit: Int) throws -> [String] {
    // Keep scripting initialization and AppleEvent handling on the app main thread.
    if !Thread.isMainThread {
        return try DispatchQueue.main.sync { try searchIDs(query, limit: limit) }
    }
    guard let script = NSAppleScript(source: searchSource) else { throw Failure.source }
    let event = NSAppleEventDescriptor(eventClass: four("ascr"), eventID: four("psbr"),
        targetDescriptor: nil, returnID: AEReturnID(-1), transactionID: AETransactionID(0))
    event.setParam(NSAppleEventDescriptor(string: "lookup"), forKeyword: four("snam"))
    let parameters = NSAppleEventDescriptor.list()
    parameters.insert(NSAppleEventDescriptor(string: query), at: 1)
    parameters.insert(NSAppleEventDescriptor(int32: Int32(limit)), at: 2)
    event.setParam(parameters, forKeyword: four("----"))
    var error: NSDictionary?
    let output = script.executeAppleEvent(event, error: &error)
    if let error = error {
        // Only a numeric error code is exposed; no private search text in logs.
        let code = (error[NSAppleScript.errorNumber] as? NSNumber)?.intValue ?? 0
        throw NSError(domain: "photos_search", code: code)
    }
    guard output.numberOfItems <= limit else { throw Failure.budget }
    var ids = [String]()
    for i in 0..<output.numberOfItems {
        guard let id = output.atIndex(i + 1)?.stringValue, !id.isEmpty, id.count <= 256 else { throw Failure.identity }
        if !ids.contains(id) { ids.append(id) }
    }
    return ids
}
func fetch(_ ids: [String]) throws -> [PHAsset] {
    guard ids.count <= 100, Set(ids).count == ids.count else { throw Failure.budget }
    let options = PHFetchOptions(); options.includeHiddenAssets = false
    let found = PHAsset.fetchAssets(withLocalIdentifiers: ids, options: options)
    var assets = [String: PHAsset]()
    found.enumerateObjects { asset, _, _ in
        if !asset.isHidden && asset.mediaType == .image { assets[asset.localIdentifier] = asset }
    }
    // Videos are deliberately excluded. Any unmapped identifier must be visible.
    let allFound = Set((0..<found.count).map { found.object(at: $0).localIdentifier })
    guard allFound == Set(ids) else { throw Failure.identity }
    return ids.compactMap { assets[$0] }
}
func metadata(_ assets: [PHAsset]) -> [[String: Any]] {
    let iso = ISO8601DateFormatter()
    return assets.map { asset in
        var row: [String: Any] = ["asset_id": asset.localIdentifier, "width": asset.pixelWidth,
            "height": asset.pixelHeight, "media_type": "image"]
        if let date = asset.creationDate { row["created_at"] = iso.string(from: date) }
        return row
    }
}
func image(_ asset: PHAsset, cloud: Bool) throws -> (CGImage?, Bool, Bool) {
    let options = PHImageRequestOptions()
    options.isNetworkAccessAllowed = cloud; options.deliveryMode = .highQualityFormat
    options.resizeMode = .exact; options.version = .current
    let done = DispatchSemaphore(value: 0)
    let lock = NSLock()
    var result: CGImage?; var inCloud = false; var progressed = false; var finished = false
    options.progressHandler = { _, _, _, _ in lock.lock(); progressed = true; lock.unlock() }
    let token = PHImageManager.default().requestImage(for: asset, targetSize: CGSize(width: 1600, height: 1600),
        contentMode: .aspectFit, options: options) { picture, info in
        if (info?[PHImageResultIsDegradedKey] as? Bool) == true { return }
        lock.lock(); defer { lock.unlock() }
        if finished { return }
        result = picture?.cgImage(forProposedRect: nil, context: nil, hints: nil)
        inCloud = (info?[PHImageResultIsInCloudKey] as? Bool) == true
        finished = true; done.signal()
    }
    if done.wait(timeout: .now() + 60) == .timedOut {
        lock.lock(); finished = true; lock.unlock()
        PHImageManager.default().cancelImageRequest(token); throw Failure.timeout
    }
    lock.lock(); defer { lock.unlock() }
    return (result, inCloud, progressed)
}
func jpeg(_ image: CGImage, edge: Int) throws -> Data {
    var currentEdge = edge
    while currentEdge >= 320 {
        let scale = min(1.0, Double(currentEdge) / Double(max(image.width, image.height)))
        let width = max(1, Int(Double(image.width) * scale)), height = max(1, Int(Double(image.height) * scale))
        guard let context = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: width * 4,
            space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { throw Failure.source }
        context.interpolationQuality = .high
        context.draw(image, in: CGRect(x: 0, y: 0, width: width, height: height))
        guard let rendered = context.makeImage() else { throw Failure.source }
        for quality in [0.75, 0.55, 0.35] {
            if let data = NSBitmapImageRep(cgImage: rendered).representation(using: .jpeg, properties: [.compressionFactor: quality]),
               data.count <= 600 * 1024 { return data }
        }
        if currentEdge == 320 { break }
        currentEdge = max(320, currentEdge * 3 / 4)
    }
    throw Failure.budget
}
func execute(_ request: [String: Any], root: URL) throws -> [String: Any] {
    var result = base(request)
    let op = request["operation"] as! String
    if op == "status" { result["status"] = "status"; return result }
    guard auth() == "authorized" || auth() == "limited" else { result["status"] = "authorization_required"; return result }
    var state = try ledger(root)
    let previous = state["seen"] as! [String]
    if op == "search" || op == "sample" {
        let limit = try integer(request["limit"], range: 1...100)
        let ids: [String]
        if op == "search" { ids = try searchIDs(request["query"] as! String, limit: limit) }
        else {
            let iso = ISO8601DateFormatter(), options = PHFetchOptions()
            options.fetchLimit = min(limit, 100 - previous.count)
            guard options.fetchLimit > 0 else { throw Failure.budget }
            options.includeHiddenAssets = false
            options.predicate = NSPredicate(format: "mediaType == %d AND creationDate >= %@ AND creationDate < %@",
                PHAssetMediaType.image.rawValue, iso.date(from: request["start"] as! String)! as NSDate,
                iso.date(from: request["end"] as! String)! as NSDate)
            options.sortDescriptors = [NSSortDescriptor(key: "creationDate", ascending: false)]
            let matches = PHAsset.fetchAssets(with: options)
            ids = (0..<matches.count).map { matches.object(at: $0).localIdentifier }
        }
        state["seen"] = try reserve(ids, previous: previous)
        try write(state, to: root.appendingPathComponent("ledger.json"), root: root)
        let assets = try fetch(ids)
        result["status"] = "read_verified"; result["items"] = metadata(assets)
        result["returned"] = assets.count; result["metadata_budget_used"] = (state["seen"] as! [String]).count
        result["candidate_limit_reached"] = ids.count == limit
    } else if op == "export" {
        let ids = request["asset_ids"] as! [String]
        guard ids.allSatisfy({ previous.contains($0) }) else { throw Failure.identity }
        let assets = try fetch(ids)
        var exports = state["exports"] as! [String: String]
        guard Set(exports.keys).union(ids).count <= 20 else { throw Failure.budget }
        let tray = root.appendingPathComponent("tray")
        _ = try safe(tray, root: root)
        if !manager.fileExists(atPath: tray.path) {
            try manager.createDirectory(at: tray, withIntermediateDirectories: false, attributes: [.posixPermissions: 0o700])
        }
        var rows = [[String: Any]]()
        for asset in assets {
            let key = SHA256.hash(data: Data(asset.localIdentifier.utf8)).map { String(format: "%02x", $0) }.joined()
            let path = try safe(tray.appendingPathComponent(key + ".jpg"), root: root)
            if exports[asset.localIdentifier] != nil { throw Failure.replay }
            let available = (try manager.attributesOfFileSystem(forPath: root.path)[.systemFreeSize] as? NSNumber)?.uint64Value ?? 0
            guard available >= 3 * 1024 * 1024 * 1024 else { throw Failure.budget }
            exports[asset.localIdentifier] = key + ".jpg"
            state["exports"] = exports
            try write(state, to: root.appendingPathComponent("ledger.json"), root: root)
            let (local, onlyCloud, _) = try image(asset, cloud: false)
            var picture = local; var downloaded = false
            if picture == nil && onlyCloud && request["allow_cloud"] as? Bool == true {
                let (loaded, _, progressed) = try image(asset, cloud: true); picture = loaded; downloaded = progressed
            }
            guard let picture = picture else {
                rows.append(["asset_id": asset.localIdentifier, "status": onlyCloud ? "cloud_required" : "unavailable"])
                continue
            }
            let data = try jpeg(picture, edge: 1600)
            let thumb = try jpeg(picture, edge: 320)
            try data.write(to: path, options: .withoutOverwriting)
            try thumb.write(to: safe(tray.appendingPathComponent(key + ".thumb.jpg"), root: root), options: .withoutOverwriting)
            rows.append(["asset_id": asset.localIdentifier, "file": key + ".jpg", "status": "copied",
                "bytes": data.count, "cloud_only_observed": onlyCloud, "download_progress_observed": downloaded,
                "sha256": SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()])
        }
        result["status"] = "export_finished"; result["items"] = rows
        result["copy_budget_used"] = exports.count
    } else { throw Failure.invalid }
    return result
}
func run(_ path: String) throws {
    let root = try rootURL(), input = try safe(URL(fileURLWithPath: path), root: root)
    let folder = input.deletingLastPathComponent()
    guard input.lastPathComponent == "request.json", folder.deletingLastPathComponent().path == root.appendingPathComponent("requests").path,
        UUID(uuidString: folder.lastPathComponent) != nil else { throw Failure.invalid }
    let request = try readObject(input, root: root); try validate(request)
    guard request["request_id"] as? String == folder.lastPathComponent else { throw Failure.invalid }
    let output = folder.appendingPathComponent("response.json")
    if manager.fileExists(atPath: output.path) { return }
    let lock = root.appendingPathComponent("pilot.lock")
    let fd = open(lock.path, O_CREAT | O_WRONLY | O_NOFOLLOW, 0o600)
    guard fd >= 0 else { throw Failure.invalid }; defer { close(fd) }
    guard flock(fd, LOCK_EX | LOCK_NB) == 0 else { throw Failure.replay }; defer { flock(fd, LOCK_UN) }
    let started = folder.appendingPathComponent("started.json")
    try write(["started": true], to: started, root: root, exclusive: true)
    let op = request["operation"] as! String
    if op == "authorize" && auth() == "not_determined" {
        PHPhotoLibrary.requestAuthorization(for: .readWrite) { _ in
            var value = base(request); value["status"] = "authorization_finished"
            do { try write(value, to: output, root: root, exclusive: true) } catch { }
            DispatchQueue.main.async { NSApplication.shared.terminate(nil) }
        }
        // Keep the cross-process lock until authorization completes in the runloop.
        while !manager.fileExists(atPath: output.path) { RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.1)) }
    } else {
        var value = base(request)
        do {
            if op == "authorize" { value["status"] = "authorization_finished" }
            else { value = try execute(request, root: root) }
        } catch let error as NSError {
            value["status"] = "failed"; value["error_domain"] = error.domain; value["error_code"] = error.code
        }
        try write(value, to: output, root: root, exclusive: true)
    }
}
func selfTest() throws {
    let id = "00000000-0000-4000-8000-000000000001"
    for op in ["status", "authorize"] { try validate(["schema": 1, "operation": op, "request_id": id]) }
    try validate(["schema": 1, "operation": "search", "request_id": id, "query": "moře \"quoted\"", "limit": 20])
    var rejected = 0
    for op in ["delete", "import", "duplicate", "edit", "unknown"] {
        do { try validate(["schema": 1, "operation": op, "request_id": id]) } catch { rejected += 1 }
    }
    for limit: Any in [0, 101, true, 1.5] {
        do { try validate(["schema": 1, "operation": "search", "request_id": id, "query": "moře", "limit": limit]) } catch { rejected += 1 }
    }
    do { _ = try reserve(["new"], previous: (0..<100).map { String($0) }) } catch { rejected += 1 }
    guard rejected == 10 else { throw Failure.invalid }
    // Real encoder regression: high-entropy synthetic pixels must fit the quota.
    var noise = [UInt8](repeating: 0, count: 1600 * 1600 * 4)
    var seed: UInt32 = 137
    for i in noise.indices { seed = seed &* 1664525 &+ 1013904223; noise[i] = UInt8(seed >> 24) }
    let data = Data(noise)
    guard let provider = CGDataProvider(data: data as CFData),
          let image = CGImage(width: 1600, height: 1600, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: 6400,
            space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue),
            provider: provider, decode: nil, shouldInterpolate: true, intent: .defaultIntent),
          let decoded = NSBitmapImageRep(data: try jpeg(image, edge: 1600)),
          decoded.pixelsWide <= 1600, decoded.pixelsHigh <= 1600 else { throw Failure.invalid }
    print("{\"self_test\":true,\"checks\":14,\"library_accessed\":false}")
}
do {
    let args = Array(CommandLine.arguments.dropFirst())
    if args == ["--self-test"] { try selfTest() }
    else if args.count == 1 {
        let app = NSApplication.shared; app.setActivationPolicy(.accessory)
        // Image callbacks can arrive on the main queue. Keep it alive during reads.
        DispatchQueue.global(qos: .userInitiated).async {
            do { try run(args[0]) } catch { fputs("photo_pilot_request_failed\n", stderr) }
            DispatchQueue.main.async { app.terminate(nil) }
        }
        app.run()
    } else { fputs("photo_pilot_request_required\n", stderr); exit(2) }
} catch { fputs("photo_pilot_self_test_failed\n", stderr); exit(2) }
