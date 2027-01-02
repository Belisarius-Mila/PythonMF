import AppKit
import Photos
import Foundation
import CryptoKit
import Darwin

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
    guard let path = Bundle.main.object(forInfoDictionaryKey: "SamanthaPhotoRoot") as? String else { throw Failure.invalid }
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
let brake = "Potvrzuji globální brzdu: rozumím riziku a chci pokračovat."
func items(_ r: [String: Any], deleting: Bool = false) throws -> [[String: String]] {
    guard let rows = r["items"] as? [[String: String]], !rows.isEmpty, rows.count <= 20 else { throw Failure.invalid }
    var seen = Set<String>()
    for row in rows {
        guard Set(row.keys) == Set(["asset_id", "fingerprint", "cloud_id"]),
              let id = row["asset_id"], !id.isEmpty, id.count <= 256, seen.insert(id).inserted,
              let fp = row["fingerprint"], fp.count == 64, fp.allSatisfy({ $0.isHexDigit }),
              let cloud = row["cloud_id"], cloud.count <= 1024, !deleting || !cloud.isEmpty else { throw Failure.invalid }
    }
    return rows
}
func validate(_ r: [String: Any]) throws {
    _ = try integer(r["schema"], range: 1...1)
    guard let id = r["request_id"] as? String, UUID(uuidString: id) != nil,
          let op = r["operation"] as? String else { throw Failure.invalid }
    var fields: Set<String> = ["schema", "request_id", "operation"]
    switch op {
    case "status", "authorize": break
    case "search":
        fields.formUnion(["query", "start", "end", "offset", "limit"])
        guard let q = r["query"] as? String, q.count <= 200,
              !q.unicodeScalars.contains(where: { CharacterSet.controlCharacters.contains($0) }),
              let a = r["start"] as? String, let b = r["end"] as? String else { throw Failure.invalid }
        _ = try integer(r["offset"], range: 0...2000); _ = try integer(r["limit"], range: 1...100)
        let iso = ISO8601DateFormatter()
        guard a.isEmpty || iso.date(from: a) != nil, b.isEmpty || iso.date(from: b) != nil else { throw Failure.invalid }
        if let x = iso.date(from: a), let y = iso.date(from: b), y <= x { throw Failure.invalid }
    case "catalog", "review_catalog":
        fields.formUnion(["start", "end"])
        let iso = ISO8601DateFormatter()
        guard let a = r["start"] as? String, let b = r["end"] as? String,
              let x = iso.date(from:a), let y = iso.date(from:b), x < y else { throw Failure.invalid }
    case "preview":
        fields.formUnion(["items", "scan_id", "byte_budget"])
        _ = try integer(r["byte_budget"],range:1...(500 * 1024 * 1024))
        guard try items(r).count <= 8, let id = r["scan_id"] as? String, UUID(uuidString:id) != nil else { throw Failure.invalid }
    case "review_verify":
        fields.insert("items"); _ = try items(r)
    case "export":
        fields.formUnion(["items", "variant", "byte_budget"]); _ = try items(r)
        guard let v = r["variant"] as? String, ["working", "original"].contains(v) else { throw Failure.invalid }
        _ = try integer(r["byte_budget"], range: 1...(500 * 1024 * 1024))
    case "delete":
        fields.formUnion(["items", "approval_id", "confirmation"])
        let selection = try items(r, deleting: true)
        guard let id = r["approval_id"] as? String, UUID(uuidString: id) != nil else { throw Failure.invalid }
        if let review = r["confirmation"] as? [String: [String]] {
            guard review.count == 2, let ids = review["review_ids"], ids.count == selection.count,
                  Set(ids).count == ids.count, ids.allSatisfy({ UUID(uuidString: $0) != nil }),
                  review["review_versions"] == selection.compactMap({ $0["fingerprint"] }) else { throw Failure.invalid }
        } else if r["confirmation"] as? String != brake { throw Failure.invalid }
    case "verify_delete":
        fields.formUnion(["source_request_id"])
        guard let id = r["source_request_id"] as? String, UUID(uuidString: id) != nil else { throw Failure.invalid }
    default: throw Failure.invalid
    }
    guard Set(r.keys) == fields else { throw Failure.invalid }
}
func base(_ r: [String: Any]) -> [String: Any] {
    return ["schema": 1, "request_id": r["request_id"]!, "operation": r["operation"]!,
        "bundle_identifier": Bundle.main.bundleIdentifier ?? "unknown", "authorization": auth(),
        "library_writes": r["operation"] as? String == "delete", "observed_at": ISO8601DateFormatter().string(from: Date())]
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
func four(_ s: String) -> UInt32 { s.utf8.reduce(0) { ($0 << 8) | UInt32($1) } }
let searchSource = """
on lookup(q)
    with timeout of 45 seconds
        tell application id "com.apple.Photos"
            set foundItems to search for q
            set foundIDs to {}
            repeat with i from 1 to (count foundItems)
                if i > 2000 then exit repeat
                set end of foundIDs to id of item i of foundItems
            end repeat
            return foundIDs
        end tell
    end timeout
end lookup
"""
func searchIDs(_ q: String) throws -> [String] {
    if !Thread.isMainThread { return try DispatchQueue.main.sync { try searchIDs(q) } }
    guard let script = NSAppleScript(source: searchSource) else { throw Failure.source }
    let event = NSAppleEventDescriptor(eventClass: four("ascr"), eventID: four("psbr"),
        targetDescriptor: nil, returnID: AEReturnID(-1), transactionID: AETransactionID(0))
    event.setParam(NSAppleEventDescriptor(string: "lookup"), forKeyword: four("snam"))
    let args = NSAppleEventDescriptor.list(); args.insert(NSAppleEventDescriptor(string: q), at: 1)
    event.setParam(args, forKeyword: four("----"))
    var error: NSDictionary?; let result = script.executeAppleEvent(event, error: &error)
    if let e = error { throw NSError(domain: "photos_search", code: (e[NSAppleScript.errorNumber] as? NSNumber)?.intValue ?? 0) }
    guard result.numberOfItems <= 2000 else { throw Failure.budget }
    var ids = [String]()
    for i in 0..<result.numberOfItems {
        guard let id = result.atIndex(i+1)?.stringValue, !id.isEmpty, id.count <= 256 else { throw Failure.identity }
        if !ids.contains(id) { ids.append(id) }
    }
    return ids
}
func fetch(_ ids: [String], strict: Bool = true) throws -> [PHAsset] {
    guard ids.count <= 2000, Set(ids).count == ids.count else { throw Failure.budget }
    let options = PHFetchOptions(); options.includeHiddenAssets = true
    options.includeAllBurstAssets = true
    options.includeAssetSourceTypes = [.typeUserLibrary, .typeCloudShared, .typeiTunesSynced]
    let result = PHAsset.fetchAssets(withLocalIdentifiers: ids, options: options)
    let all = (0..<result.count).map { result.object(at: $0) }
    if strict && Set(all.map { $0.localIdentifier }) != Set(ids) { throw Failure.identity }
    return all.filter { $0.mediaType == .image }
}
func cloudIDs(_ assets: [PHAsset]) -> [String: String] {
    var result = [String: String]()
    let mappings = PHPhotoLibrary.shared().cloudIdentifierMappings(forLocalIdentifiers: assets.map { $0.localIdentifier })
    for asset in assets {
        if case .success(let value)? = mappings[asset.localIdentifier] { result[asset.localIdentifier] = value.stringValue }
    }
    return result
}
func snapshot(_ a: PHAsset, cloud: String) -> [String: Any] {
    let values: [String: Any] = ["asset_id": a.localIdentifier,
        "created": a.creationDate?.timeIntervalSince1970 ?? 0, "modified": a.modificationDate?.timeIntervalSince1970 ?? 0,
        "width": a.pixelWidth, "height": a.pixelHeight]
    let bytes = try! JSONSerialization.data(withJSONObject: values, options: [.sortedKeys])
    var row = values
    row["fingerprint"] = SHA256.hash(data: bytes).map { String(format: "%02x", $0) }.joined()
    row["cloud_id"] = cloud; row["can_delete"] = a.canPerform(.delete) && !cloud.isEmpty
    row["created_at"] = a.creationDate.map { ISO8601DateFormatter().string(from: $0) } ?? ""
    return row
}
func validateSnapshots(_ expected: [[String: String]], actual: [[String: Any]], requireCloud: Bool) throws {
    guard actual.count == expected.count else { throw Failure.identity }
    for row in expected {
        guard let current = actual.first(where: { $0["asset_id"] as? String == row["asset_id"] }),
              current["fingerprint"] as? String == row["fingerprint"] else { throw Failure.identity }
        if requireCloud {
            guard current["cloud_id"] as? String == row["cloud_id"], row["cloud_id"]?.isEmpty == false,
                  current["can_delete"] as? Bool == true else { throw Failure.identity }
        }
    }
}
func guardedDelete(_ request: [String: Any], authorization: String, actual: [[String: Any]], mutate: () -> Void) throws {
    try validate(request)
    guard request["operation"] as? String == "delete", authorization == "authorized" else { throw Failure.permission }
    try validateSnapshots(try items(request, deleting: true), actual: actual, requireCloud: true)
    mutate()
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
func fileHash(_ url: URL) throws -> String {
    let h = try FileHandle(forReadingFrom: url); defer { try? h.close() }
    var hash = SHA256()
    while let data = try h.read(upToCount: 1024 * 1024), !data.isEmpty { hash.update(data: data) }
    return hash.finalize().map { String(format: "%02x", $0) }.joined()
}
func original(_ asset: PHAsset, output: URL, budget: Int) throws -> (Int, Bool) {
    guard let resource = PHAssetResource.assetResources(for: asset).first(where: { $0.type == .photo || $0.type == .fullSizePhoto }) else { throw Failure.source }
    try Data().write(to: output, options: .withoutOverwriting)
    let handle = try FileHandle(forWritingTo: output); defer { try? handle.close() }
    let options = PHAssetResourceRequestOptions(); options.isNetworkAccessAllowed = true
    let done = DispatchSemaphore(value: 0), lock = NSLock()
    var bytes = 0; var failed = false; var finished = false; var progressed = false
    options.progressHandler = { _ in lock.lock(); progressed = true; lock.unlock() }
    let token = PHAssetResourceManager.default().requestData(for: resource, options: options, dataReceivedHandler: { data in
        lock.lock(); defer { lock.unlock() }
        if finished || failed { return }
        let free = (try? manager.attributesOfFileSystem(forPath: output.deletingLastPathComponent().path)[.systemFreeSize] as? NSNumber)?.uint64Value ?? 0
        if bytes + data.count > min(budget, 128 * 1024 * 1024) || free < 3 * 1024 * 1024 * 1024 { failed = true; return }
        do { try handle.write(contentsOf: data); bytes += data.count } catch { failed = true }
    }, completionHandler: { error in
        lock.lock(); if error != nil { failed = true }; finished = true; lock.unlock(); done.signal()
    })
    if done.wait(timeout: .now()+180) == .timedOut {
        lock.lock(); finished = true; failed = true; lock.unlock()
        PHAssetResourceManager.default().cancelDataRequest(token); throw Failure.timeout
    }
    lock.lock(); defer { lock.unlock() }
    guard !failed else { throw Failure.budget }
    return (bytes, progressed)
}
// Compare Photos resources as a multiset including edits, RAW and the Live Photo movie.
func resourceSignature(_ asset: PHAsset, deadline: DispatchTime) throws -> String {
    let resources = PHAssetResource.assetResources(for: asset)
    guard !resources.isEmpty else { throw Failure.source }
    var parts = [String]()
    for resource in resources {
        guard DispatchTime.now() < deadline else { throw Failure.timeout }
        let lock = NSLock(), done = DispatchSemaphore(value: 0)
        var hash = SHA256(), length = 0, failed = false
        let options = PHAssetResourceRequestOptions()
        options.isNetworkAccessAllowed = false
        let reader = PHAssetResourceManager.default()
        let token = reader.requestData(for:resource, options:options, dataReceivedHandler:{ data in
            lock.lock(); defer { lock.unlock() }
            length += data.count
            if length > 128*1024*1024 { failed = true }
            if !failed { hash.update(data:data) }
        }, completionHandler:{ error in
            lock.lock(); failed = failed || error != nil; lock.unlock(); done.signal()
        })
        if done.wait(timeout:deadline) == .timedOut {
            reader.cancelDataRequest(token); throw Failure.timeout
        }
        lock.lock()
        let ok = !failed && length > 0
        let digest = hash.finalize().map { String(format:"%02x",$0) }.joined()
        lock.unlock()
        guard ok else { throw Failure.source }
        parts.append(String(resource.type.rawValue) + ":" + resource.uniformTypeIdentifier + ":" + digest)
    }
    let bytes = try JSONSerialization.data(withJSONObject:parts.sorted())
    return SHA256.hash(data:bytes).map { String(format:"%02x",$0) }.joined()
}
func originalExtension(_ asset: PHAsset) -> String {
    let name = PHAssetResource.assetResources(for: asset).first(where: { $0.type == .photo || $0.type == .fullSizePhoto })?.originalFilename ?? "photo.bin"
    let ext = (name as NSString).pathExtension.lowercased()
    return ["heic", "heif", "jpg", "jpeg", "png", "dng", "tif", "tiff"].contains(ext) ? ext : "bin"
}
func remaining(_ ids: [String]) -> [String] {
    let options = PHFetchOptions(); options.includeHiddenAssets = true
    options.includeAllBurstAssets = true
    options.includeAssetSourceTypes = [.typeUserLibrary, .typeCloudShared, .typeiTunesSynced]
    let found = PHAsset.fetchAssets(withLocalIdentifiers: ids, options: options)
    return (0..<found.count).map { found.object(at: $0).localIdentifier }
}
func anchor(excluding: [String]) -> [String: Any]? {
    let options = PHFetchOptions(); options.fetchLimit = excluding.count + 1; options.includeHiddenAssets = false
    let found = PHAsset.fetchAssets(with: options)
    for i in 0..<found.count {
        let a = found.object(at: i)
        if a.mediaType == .image && !a.isHidden && !excluding.contains(a.localIdentifier) {
            let cloud = cloudIDs([a])[a.localIdentifier] ?? ""
            if !cloud.isEmpty { return snapshot(a, cloud: cloud) }
        }
    }
    return nil
}
func anchorMatches(_ record: [String: Any]) -> Bool {
    guard let saved = record["anchor"] as? [String: Any], let id = saved["asset_id"] as? String,
          let a = try? fetch([id]), a.count == 1,
          let cloud = cloudIDs(a)[id], cloud == saved["cloud_id"] as? String,
          snapshot(a[0], cloud: cloud)["fingerprint"] as? String == saved["fingerprint"] as? String else { return false }
    return true
}
func completeCatalog(count: Int, at: (Int) -> [String:Any]) -> [[String:Any]] {
    return (0..<count).map { at($0) }
}
func execute(_ r: [String: Any], root: URL) throws -> [String: Any] {
    var result = base(r); let op = r["operation"] as! String
    if op == "status" { result["status"] = "status"; return result }
    guard auth() == "authorized" || auth() == "limited" else { result["status"] = "authorization_required"; return result }
    if op == "catalog" || op == "review_catalog" {
        guard auth() == "authorized" else { throw Failure.permission }
        let iso = ISO8601DateFormatter(), options = PHFetchOptions()
        options.includeHiddenAssets = op == "catalog"
        options.includeAllBurstAssets = op == "catalog"
        options.includeAssetSourceTypes = [.typeUserLibrary, .typeCloudShared, .typeiTunesSynced]
        options.predicate = NSPredicate(format:"mediaType == %d AND creationDate >= %@ AND creationDate < %@",
            PHAssetMediaType.image.rawValue, iso.date(from:r["start"] as! String)! as NSDate, iso.date(from:r["end"] as! String)! as NSDate)
        options.sortDescriptors = [NSSortDescriptor(key:"creationDate",ascending:true)]
        let found = PHAsset.fetchAssets(with:options)
        let rows = completeCatalog(count:found.count) { index in
            let asset = found.object(at:index)
            var row = snapshot(asset,cloud:"")
            if op == "review_catalog" {
                row["screenshot"] = asset.mediaSubtypes.contains(.photoScreenshot)
                row["favorite"] = asset.isFavorite
                row["live"] = asset.mediaSubtypes.contains(.photoLive)
            }
            return row
        }
        let directory = try safe(root.appendingPathComponent("exports").appendingPathComponent(r["request_id"] as! String),root:root)
        try manager.createDirectory(at:directory,withIntermediateDirectories:true,attributes:[.posixPermissions:0o700])
        let path = directory.appendingPathComponent("catalog.json")
        let bytes = try JSONSerialization.data(withJSONObject:rows,options:[.sortedKeys])
        guard bytes.count <= 256 * 1024 * 1024 else { throw Failure.budget }
        try bytes.write(to:path,options:.withoutOverwriting)
        result["catalog"] = (r["request_id"] as! String) + "/catalog.json"
        result["sha256"] = try fileHash(path); result["total"] = rows.count
        result["status"] = "catalog_ready"
    } else if op == "review_verify" {
        let expected = try items(r)
        let deadline = DispatchTime.now() + 90
        var rows = [[String:String]]()
        for item in expected {
            let id = item["asset_id"]!
            guard let asset = try fetch([id]).first else { throw Failure.identity }
            try validateSnapshots([item],actual:[snapshot(asset,cloud:cloudIDs([asset])[id] ?? "")],requireCloud:false)
            rows.append(["asset_id":id, "signature":(try? resourceSignature(asset,deadline:deadline)) ?? ""])
        }
        result["items"] = rows; result["status"] = "resources_checked"
    } else if op == "preview" {
        guard auth() == "authorized" else { throw Failure.permission }
        let expected = try items(r), scan = r["scan_id"] as! String
        let free = (try manager.attributesOfFileSystem(forPath:root.path)[.systemFreeSize] as? NSNumber)?.uint64Value ?? 0
        guard free >= 3 * 1024 * 1024 * 1024 else { throw Failure.budget }
        let directory = try safe(root.appendingPathComponent("inspection").appendingPathComponent(scan),root:root)
        try manager.createDirectory(at:directory,withIntermediateDirectories:true,attributes:[.posixPermissions:0o700])
        var rows = [[String:Any]]()
        var budget = try integer(r["byte_budget"],range:1...(500 * 1024 * 1024))
        for (i,item) in expected.enumerated() {
            do {
                let assets = try fetch([item["asset_id"]!]), clouds = cloudIDs(assets)
                try validateSnapshots([item],actual:assets.map { snapshot($0,cloud:clouds[$0.localIdentifier] ?? "") },requireCloud:false)
                let (local,inCloud,_) = try image(assets[0],cloud:false)
                let picture = try local ?? (inCloud ? image(assets[0],cloud:true).0 : nil)
                guard let picture = picture else { throw Failure.source }
                let bytes = try jpeg(picture,edge:1600), path = directory.appendingPathComponent("slot\(i).jpg")
                guard bytes.count <= budget else { throw Failure.budget }
                try bytes.write(to:path,options:.atomic); budget -= bytes.count
                var row = snapshot(assets[0],cloud:clouds[assets[0].localIdentifier] ?? "")
                row["favorite"] = assets[0].isFavorite
                row["edited"] = PHAssetResource.assetResources(for: assets[0]).contains { $0.type == .adjustmentData }
                row["live"] = assets[0].mediaSubtypes.contains(.photoLive)
                row["screenshot"] = assets[0].mediaSubtypes.contains(.photoScreenshot)
                row["file"] = scan + "/" + path.lastPathComponent; row["sha256"] = try fileHash(path)
                rows.append(row)
            } catch { rows.append(["asset_id":item["asset_id"]!,"unavailable":true]) }
        }
        result["items"] = rows; result["status"] = "preview_ready"
    } else if op == "search" {
        let q = r["query"] as! String, iso = ISO8601DateFormatter()
        let start = iso.date(from: r["start"] as! String), end = iso.date(from: r["end"] as! String)
        let limit = try integer(r["limit"], range: 1...100), offset = try integer(r["offset"], range: 0...2000)
        var assets: [PHAsset]; var truncated = false
        if !q.isEmpty {
            let ids = try searchIDs(q); truncated = ids.count == 2000
            assets = try fetch(ids, strict: false)
        } else {
            let options = PHFetchOptions(); options.includeHiddenAssets = false
            options.predicate = NSPredicate(format: "mediaType == %d", PHAssetMediaType.image.rawValue)
            var predicates = [NSPredicate(format: "mediaType == %d", PHAssetMediaType.image.rawValue)]
            if let a = start { predicates.append(NSPredicate(format: "creationDate >= %@", a as NSDate)) }
            if let b = end { predicates.append(NSPredicate(format: "creationDate < %@", b as NSDate)) }
            options.predicate = NSCompoundPredicate(andPredicateWithSubpredicates: predicates)
            options.sortDescriptors = [NSSortDescriptor(key: "creationDate", ascending: false)]
            options.fetchLimit = offset + limit + 1
            let found = PHAsset.fetchAssets(with: options)
            assets = (0..<found.count).map { found.object(at: $0) }.filter { !$0.isHidden && $0.mediaType == .image }
        }
        assets = assets.filter { a in
            guard let date = a.creationDate else { return start == nil }
            return (start == nil || date >= start!) && (end == nil || date < end!)
        }.sorted { ($0.creationDate ?? .distantPast) > ($1.creationDate ?? .distantPast) }
        let chosen = Array(assets.dropFirst(offset).prefix(limit)), clouds = cloudIDs(chosen)
        result["items"] = chosen.map { snapshot($0, cloud: clouds[$0.localIdentifier] ?? "") }
        result["has_more"] = assets.count > offset + limit
        result["next_offset"] = offset + chosen.count; result["truncated"] = truncated
        result["status"] = "read_verified"
    } else if op == "export" {
        let expected = try items(r), assets = try fetch(expected.map { $0["asset_id"]! })
        let clouds = cloudIDs(assets)
        try validateSnapshots(expected, actual: assets.map { snapshot($0, cloud: clouds[$0.localIdentifier] ?? "") }, requireCloud: false)
        var budget = try integer(r["byte_budget"], range: 1...(500 * 1024 * 1024))
        let directory = try safe(root.appendingPathComponent("exports").appendingPathComponent(r["request_id"] as! String), root: root)
        try manager.createDirectory(at: directory, withIntermediateDirectories: true, attributes: [.posixPermissions: 0o700])
        var rows = [[String: Any]]()
        for a in assets {
            let free = (try manager.attributesOfFileSystem(forPath: root.path)[.systemFreeSize] as? NSNumber)?.uint64Value ?? 0
            guard free >= 3 * 1024 * 1024 * 1024 else { throw Failure.budget }
            let key = SHA256.hash(data: Data(a.localIdentifier.utf8)).map { String(format: "%02x", $0) }.joined()
            var row: [String: Any] = ["asset_id": a.localIdentifier]
            row["snapshot"] = snapshot(a, cloud: clouds[a.localIdentifier] ?? "")
            if r["variant"] as? String == "original" {
                let name = key + ".original." + originalExtension(a)
                let path = try safe(directory.appendingPathComponent(name), root: root)
                let (bytes, cloud) = try original(a, output: path, budget: budget)
                budget -= bytes; row["file"] = (r["request_id"] as! String) + "/" + name
                row["bytes"] = bytes; row["cloud_download_observed"] = cloud; row["sha256"] = try fileHash(path)
            } else {
                let (local, onlyCloud, _) = try image(a, cloud: false)
                var picture = local; var progressed = false
                if picture == nil && onlyCloud { let x = try image(a, cloud: true); picture = x.0; progressed = x.2 }
                guard let picture = picture else { throw Failure.source }
                let data = try jpeg(picture, edge: 1600), thumb = try jpeg(picture, edge: 320)
                guard data.count + thumb.count <= budget else { throw Failure.budget }
                let path = try safe(directory.appendingPathComponent(key + ".jpg"), root: root)
                let small = try safe(directory.appendingPathComponent(key + ".thumb.jpg"), root: root)
                try data.write(to: path, options: .withoutOverwriting); try thumb.write(to: small, options: .withoutOverwriting)
                budget -= data.count + thumb.count
                row["file"] = (r["request_id"] as! String) + "/" + path.lastPathComponent
                row["thumb"] = (r["request_id"] as! String) + "/" + small.lastPathComponent
                row["bytes"] = data.count; row["sha256"] = try fileHash(path)
                row["cloud_only_observed"] = onlyCloud; row["cloud_download_observed"] = progressed
            }
            rows.append(row)
        }
        result["items"] = rows; result["status"] = "export_finished"
    } else if op == "delete" {
        guard auth() == "authorized" else { throw Failure.permission }
        let expected = try items(r, deleting: true), ids = expected.map { $0["asset_id"]! }
        let assets = try fetch(ids), clouds = cloudIDs(assets)
        try validateSnapshots(expected, actual: assets.map { snapshot($0, cloud: clouds[$0.localIdentifier] ?? "") }, requireCloud: true)
        var record: [String: Any] = ["items": expected, "approval_id": r["approval_id"]!]
        if let a = anchor(excluding: ids) { record["anchor"] = a }
        let requestDir = root.appendingPathComponent("requests").appendingPathComponent(r["request_id"] as! String)
        try write(record, to: requestDir.appendingPathComponent("delete_attempt.json"), root: root, exclusive: true)
        let done = DispatchSemaphore(value: 0), lock = NSLock(); var success = false; var errorCode = 0
        try guardedDelete(r, authorization: auth(), actual: assets.map { snapshot($0, cloud: clouds[$0.localIdentifier] ?? "") }) {
            PHPhotoLibrary.shared().performChanges({ PHAssetChangeRequest.deleteAssets(assets as NSArray) }) { ok, error in
                lock.lock(); success = ok; errorCode = (error as NSError?)?.code ?? 0; lock.unlock(); done.signal()
            }
        }
        let finished = done.wait(timeout: .now()+120) == .success
        lock.lock(); let ok = success, code = errorCode; lock.unlock()
        result["attempted"] = true
        if finished && ok && auth() == "authorized" && remaining(ids).isEmpty {
            result["status"] = "deleted_verified"; result["deleted_count"] = ids.count
        } else {
            result["status"] = "delete_unknown"; result["error_code"] = code
        }
    } else if op == "verify_delete" {
        guard auth() == "authorized" else { throw Failure.permission }
        let dir = root.appendingPathComponent("requests").appendingPathComponent(r["source_request_id"] as! String)
        let record = try readObject(dir.appendingPathComponent("delete_attempt.json"), root: root)
        guard let expected = record["items"] as? [[String: String]] else { throw Failure.identity }
        if anchorMatches(record) && remaining(expected.map { $0["asset_id"]! }).isEmpty {
            result["status"] = "deleted_verified"; result["deleted_count"] = expected.count
        } else { result["status"] = "delete_unknown" }
    } else { throw Failure.invalid }
    return result
}
func withBridgeLock(_ root: URL, body: () throws -> Void) throws {
    let path = try safe(root.appendingPathComponent("bridge.lock"), root:root)
    let fd = open(path.path, O_CREAT | O_WRONLY | O_NOFOLLOW, 0o600)
    guard fd >= 0 else { throw Failure.invalid }; defer { close(fd) }
    while flock(fd, LOCK_EX) != 0 { if errno != EINTR { throw Failure.source } }
    defer { flock(fd, LOCK_UN) }
    try body()
}
func run(_ path: String) throws {
    let root = try rootURL(), input = try safe(URL(fileURLWithPath: path), root: root)
    let dir = input.deletingLastPathComponent()
    guard input.lastPathComponent == "request.json", dir.deletingLastPathComponent().path == root.appendingPathComponent("requests").path,
          UUID(uuidString: dir.lastPathComponent) != nil else { throw Failure.invalid }
    let r = try readObject(input, root: root); try validate(r)
    guard r["request_id"] as? String == dir.lastPathComponent else { throw Failure.invalid }
    let output = dir.appendingPathComponent("response.json")
    if manager.fileExists(atPath: output.path) { return }
    try withBridgeLock(root) { try runLocked(r, dir:dir, root:root, output:output) }
}
func runLocked(_ r: [String:Any], dir: URL, root: URL, output: URL) throws {
    if manager.fileExists(atPath: output.path) { return }
    try write(["started": true], to: dir.appendingPathComponent("started.json"), root: root, exclusive: true)
    let op = r["operation"] as! String
    if op == "authorize" && auth() == "not_determined" {
        let done = DispatchSemaphore(value: 0)
        PHPhotoLibrary.requestAuthorization(for: .readWrite) { _ in done.signal() }
        done.wait()
        var result = base(r); result["status"] = "authorization_finished"
        try write(result, to: output, root: root, exclusive: true)
    } else {
        var result = base(r)
        do {
            if op == "authorize" { result["status"] = "authorization_finished" }
            else { result = try execute(r, root: root) }
        } catch let error as NSError {
            result["status"] = op == "delete" ? "delete_unknown" : "failed"
            result["error_domain"] = error.domain; result["error_code"] = error.code
        }
        try write(result, to: output, root: root, exclusive: true)
    }
}
func selfTest() throws {
    let id = "00000000-0000-4000-8000-000000000001", fp = String(repeating: "a", count: 64)
    let item = ["asset_id": "asset", "fingerprint": fp, "cloud_id": "cloud"]
    try validate(["schema": 1, "operation": "status", "request_id": id])
    try validate(["schema": 1, "operation": "search", "request_id": id, "query": "moře", "start": "", "end": "", "offset": 0, "limit": 20])
    var rejected = 0
    for op in ["purge", "import", "edit", "delete_all", "execute"] {
        do { try validate(["schema": 1, "operation": op, "request_id": id]) } catch { rejected += 1 }
    }
    for word in ["", "ano", "true"] {
        do { try validate(["schema":1,"operation":"delete","request_id":id,"items":[item],"approval_id":id,"confirmation":word]) } catch { rejected += 1 }
    }
    let actual: [String: Any] = ["asset_id": "asset", "fingerprint": fp, "cloud_id": "cloud", "can_delete": true]
    try validateSnapshots([item], actual: [actual], requireCloud: true)
    for field in ["asset_id", "fingerprint", "cloud_id", "can_delete"] {
        var wrong = actual; wrong[field] = field == "can_delete" ? false : "changed"
        do { try validateSnapshots([item], actual: [wrong], requireCloud: true) } catch { rejected += 1 }
    }
    guard rejected == 12 else { throw Failure.invalid }
    var noise = [UInt8](repeating: 0, count: 1600 * 1600 * 4); var seed: UInt32 = 137
    for i in noise.indices { seed = seed &* 1664525 &+ 1013904223; noise[i] = UInt8(seed >> 24) }
    guard let provider = CGDataProvider(data: Data(noise) as CFData),
          let image = CGImage(width:1600,height:1600,bitsPerComponent:8,bitsPerPixel:32,bytesPerRow:6400,
            space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGBitmapInfo(rawValue:CGImageAlphaInfo.noneSkipLast.rawValue),
            provider:provider,decode:nil,shouldInterpolate:true,intent:.defaultIntent),
          let decoded = NSBitmapImageRep(data: try jpeg(image, edge:1600)), decoded.pixelsWide <= 1600 else { throw Failure.budget }
    print("{\"self_test\":true,\"checks\":16,\"library_accessed\":false}")
}
#if !PHOTO_BRIDGE_TESTS
do {
    let args = Array(CommandLine.arguments.dropFirst())
    if args == ["--self-test"] { try selfTest() }
    else if args.count == 1 {
        let app = NSApplication.shared; app.setActivationPolicy(.accessory)
        DispatchQueue.global(qos: .userInitiated).async {
            do { try run(args[0]) } catch { fputs("photo_library_request_failed\n", stderr) }
            DispatchQueue.main.async { app.terminate(nil) }
        }
        app.run()
    } else { exit(2) }
} catch { fputs("photo_library_self_test_failed\n", stderr); exit(2) }
#endif
