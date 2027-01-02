// Concatenated after the production bridge under PHOTO_BRIDGE_TESTS. No Photos call is made.
let contractID = "00000000-0000-4000-8000-000000000001"
let contractItem = ["asset_id":"fixture","fingerprint":String(repeating:"a",count:64),"cloud_id":"cloud-fixture"]
let contractActual: [String:Any] = ["asset_id":"fixture","fingerprint":contractItem["fingerprint"]!,"cloud_id":"cloud-fixture","can_delete":true]
let contractRequest: [String:Any] = ["schema":1,"operation":"delete","request_id":contractID,"items":[contractItem],"approval_id":contractID,"confirmation":brake]
var mutations = 0, refusals = 0
func testQueuedRecovery() throws {
    let root = manager.temporaryDirectory.resolvingSymlinksInPath().appendingPathComponent(UUID().uuidString)
    try manager.createDirectory(at:root, withIntermediateDirectories:true)
    defer { try? manager.removeItem(at:root) }
    // A recovered request already holds the start marker. Late native delivery must stop here.
    let marker = root.appendingPathComponent("started.json")
    try write(["started":false,"closed_unstarted":contractID], to:marker, root:root, exclusive:true)
    do {
        try write(["started":true], to:marker, root:root, exclusive:true)
        throw Failure.source
    } catch Failure.source { throw Failure.source } catch {}
    let waiting = DispatchSemaphore(value:0), entered = DispatchSemaphore(value:0)
    try withBridgeLock(root) {
        DispatchQueue.global().async {
            waiting.signal()
            try? withBridgeLock(root) { entered.signal() }
        }
        guard waiting.wait(timeout:.now()+2) == .success,
              entered.wait(timeout:.now()+0.1) == .timedOut else { throw Failure.source }
    }
    guard entered.wait(timeout:.now()+2) == .success else { throw Failure.source }
}
func expectRefusal(_ request: [String:Any], _ authorization: String = "authorized", _ actual: [[String:Any]] = [contractActual]) throws {
    let before = mutations
    do { try guardedDelete(request, authorization:authorization, actual:actual) { mutations += 1 }; throw Failure.source }
    catch Failure.source { throw Failure.source }
    catch { guard before == mutations else { throw Failure.source }; refusals += 1 }
}
do {
    try selfTest()
    try testQueuedRecovery()
    let catalog = completeCatalog(count:2201) { ["asset_id":String($0)] }
    guard catalog.count == 2201, catalog.last?["asset_id"] as? String == "2200" else { throw Failure.source }
    try validate(["schema":1,"request_id":contractID,"operation":"catalog","start":"2000-01-01T00:00:00+01:00","end":"2026-12-01T00:00:00+01:00"])
    try validate(["schema":1,"request_id":contractID,"operation":"preview","scan_id":contractID,"items":[contractItem],"byte_budget":10000000])
    do {
        try validate(["schema":1,"request_id":contractID,"operation":"preview","scan_id":contractID,"items":Array(repeating:contractItem,count:9),"byte_budget":10000000])
        throw Failure.source
    } catch Failure.source { throw Failure.source } catch { }

    for word in ["", "ano", "true", brake + " "] { var r=contractRequest; r["confirmation"]=word; try expectRefusal(r) }
    for auth in ["denied","limited","not_determined","restricted"] { try expectRefusal(contractRequest,auth) }
    for field in ["asset_id","fingerprint","cloud_id","can_delete"] { var a=contractActual; a[field] = field == "can_delete" ? false : "changed"; try expectRefusal(contractRequest,"authorized",[a]) }
    for ids in [[],[contractItem,contractItem],Array(repeating:contractItem,count:21)] { var r=contractRequest; r["items"]=ids; try expectRefusal(r) }
    for field in ["approval_id","request_id"] { var r=contractRequest; r[field]="bad"; try expectRefusal(r) }
    var extra=contractRequest; extra["purge"]=true; try expectRefusal(extra)
    try expectRefusal(contractRequest,"authorized",[])
    try guardedDelete(contractRequest,authorization:"authorized",actual:[contractActual]) { mutations += 1 }
    guard mutations == 1, refusals == 19 else { throw Failure.source }
    let version = contractItem["fingerprint"]!
    var review = contractRequest
    for bad in [["review_ids":[contractID]], ["review_ids":["bad"],"review_versions":[version]],
                ["review_ids":[contractID],"review_versions":["stale"]],
                ["review_ids":[contractID],"review_versions":[version],"extra":[version]]] {
        review["confirmation"] = bad
        try expectRefusal(review)
    }
    review["confirmation"] = ["review_ids":[contractID],"review_versions":[version]]
    let submitted = try JSONSerialization.data(withJSONObject:review)
    guard let decoded = try JSONSerialization.jsonObject(with:submitted) as? [String:Any] else { throw Failure.source }
    try expectRefusal(decoded,"limited")
    try expectRefusal(decoded,"authorized",[])
    try guardedDelete(decoded,authorization:"authorized",actual:[contractActual]) { mutations += 1 }
    guard mutations == 2, refusals == 25 else { throw Failure.source }
    print("native_delete_contract_passed refusals=25 synthetic_mutations=2 library_accessed=false")
} catch { print("native_contract_failed \(error)"); exit(2) }
