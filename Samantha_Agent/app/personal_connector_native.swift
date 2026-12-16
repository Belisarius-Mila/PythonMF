// Narrow WhatsApp UI adapter. JSON stdin only; no shell, arbitrary app or URL.
// A trusted Python controller commits the no-replay receipt before invocation.
import AppKit
import ApplicationServices
import CryptoKit
import SQLite3

struct FileItem: Decodable { let file:String, sha256:String }
struct Payload: Decodable {
 let phone:String?, group:String?, group_id:String?, text:String
 let file:String?, sha256:String?, files:[FileItem]?, automatic:Bool
 let expires_at: Double, request_id: String, generation: String, digest: String
}
enum Stop: Error { case unavailable, changed, ambiguous }
func output(_ value:[String:Any]) { if let d=try? JSONSerialization.data(withJSONObject:value,options:[.sortedKeys]) { print(String(decoding:d,as:UTF8.self)) } }
func attr(_ e:AXUIElement,_ key:String)->CFTypeRef? {var v:CFTypeRef?;guard AXUIElementCopyAttributeValue(e,key as CFString,&v) == .success else{return nil};return v}
func string(_ e:AXUIElement,_ key:String)->String {attr(e,key) as? String ?? ""}
func norm(_ s:String)->String {s.unicodeScalars.filter{!CharacterSet.controlCharacters.contains($0) && !CharacterSet(charactersIn:"\u{200e}\u{200f}\u{202a}\u{202b}\u{202c}").contains($0)}.map(String.init).joined().replacingOccurrences(of:"_",with:" ").split(whereSeparator:{$0.isWhitespace}).joined(separator:" ").lowercased()}
func label(_ e:AXUIElement)->String { [kAXTitleAttribute,kAXDescriptionAttribute,kAXValueAttribute].map{string(e,$0)}.filter{!$0.isEmpty}.joined(separator:" ") }
func children(_ e:AXUIElement)->[AXUIElement] {
 let nodes=attr(e,kAXChildrenAttribute) as? [AXUIElement] ?? []
 let sheets=attr(e,"AXSheets") as? [AXUIElement] ?? []
 return nodes+sheets.filter{sheet in !nodes.contains(where:{CFEqual(sheet,$0)})}
}
func walk(_ e:AXUIElement,depth:Int=0)->[AXUIElement] {if depth>20{return []};var result=[e];for child in children(e).prefix(800){result+=walk(child,depth:depth+1);if result.count>12000{break}};return result}
func element(_ value:CFTypeRef?)->AXUIElement? {guard let value=value,CFGetTypeID(value)==AXUIElementGetTypeID() else{return nil};return unsafeBitCast(value,to:AXUIElement.self)}
func elements(_ app:AXUIElement)->[AXUIElement] {var roots=attr(app,kAXWindowsAttribute) as? [AXUIElement] ?? [];if let menu=element(attr(app,kAXMenuBarAttribute)){roots.append(menu)};return roots.flatMap{walk($0)}}
func one(_ list:[AXUIElement],_ test:(AXUIElement)->Bool)throws->AXUIElement {let values=list.filter(test);guard values.count==1 else{throw Stop.ambiguous};return values[0]}
func byId(_ app:AXUIElement,_ id:String)throws->AXUIElement {
 if ["WAActionSheetController_Document","open-panel","OKButton"].contains(id) {
  return try one(elements(app)){string($0,kAXIdentifierAttribute)==id}
 }
 let roots=id=="UIMenuChatListIdentifier" ? [element(attr(app,kAXMenuBarAttribute))].compactMap{$0}:activeRoots(app)
 let matches=roots.flatMap{controls($0)}.filter{string($0,kAXIdentifierAttribute)==id}
 // Catalyst mirrors an ID on the row and its embedded control. Only collapse
 // ancestors of that same control. Distinct matches remain ambiguous.
 return try one(matches){node in
  !children(node).contains{child in matches.contains(where:{CFEqual(child,$0)})}
 }
}
var targetPID:pid_t? = nil
func sessionReady()->Bool {
 guard let session=CGSessionCopyCurrentDictionary() as? [String:Any],
       session[kCGSessionOnConsoleKey as String] as? Bool == true,
       session[kCGSessionLoginDoneKey as String] as? Bool == true else{return false}
 return session["CGSSessionScreenIsLocked"] as? Bool != true
}
func frontmost()->Bool {
 guard sessionReady(), let pid=targetPID,NSWorkspace.shared.frontmostApplication?.processIdentifier==pid,
       let focused=element(attr(AXUIElementCreateSystemWide(),kAXFocusedApplicationAttribute)) else{return false}
 var actual:pid_t=0;guard AXUIElementGetPid(focused,&actual) == .success else{return false};return actual==pid
}
func press(_ e:AXUIElement)throws {guard frontmost() else{throw Stop.changed};guard AXUIElementPerformAction(e,kAXPressAction as CFString) == .success else{throw Stop.unavailable}}
func uiTick(){
 // NSWorkspace delivers foreground changes on the main run loop.
 RunLoop.current.run(until:Date(timeIntervalSinceNow:0.25))
}
func waitFor<T>(_ predicate:()->T?)->T? {for _ in 0..<24{if let v=predicate(){return v};uiTick()};return nil}
func key(_ code:CGKeyCode,flags:CGEventFlags=[]){guard frontmost() else{return};let source=CGEventSource(stateID:.combinedSessionState);for down in [true,false]{let e=CGEvent(keyboardEventSource:source,virtualKey:code,keyDown:down);e?.flags=flags;e?.post(tap:.cghidEventTap)}}
func paste(_ text:String){
 guard frontmost() else{return}
 let board=NSPasteboard.general
 let old=board.pasteboardItems?.map{item -> [NSPasteboard.PasteboardType:Data] in var saved:[NSPasteboard.PasteboardType:Data]=[:];for type in item.types{saved[type]=item.data(forType:type)};return saved} ?? []
 board.prepareForNewContents(with:.currentHostOnly);board.setString(text,forType:.string);let count=board.changeCount
 key(9,flags:.maskCommand);Thread.sleep(forTimeInterval:0.3)
 if board.changeCount==count{board.prepareForNewContents(with:.currentHostOnly);let items=old.map{saved -> NSPasteboardItem in let i=NSPasteboardItem();for(type,data)in saved{i.setData(data,forType:type)};return i};board.writeObjects(items)}
}
func setText(_ e:AXUIElement,_ value:String)throws {
 guard frontmost() else{throw Stop.changed}
 if AXUIElementSetAttributeValue(e,kAXValueAttribute as CFString,value as CFString) != .success {
  guard AXUIElementSetAttributeValue(e,kAXFocusedAttribute as CFString,kCFBooleanTrue) == .success else{throw Stop.unavailable};paste(value)
 }
 guard string(e,kAXValueAttribute).utf8.elementsEqual(value.utf8) else{throw Stop.changed}
}
func digits(_ s:String)->String{s.filter{$0.isNumber}}
func privateRoot()->URL {URL(fileURLWithPath:CommandLine.arguments[0]).standardizedFileURL.deletingLastPathComponent().deletingLastPathComponent()}
// An empty subject is never a display-name match. Only a pinned, untitled
// group may use its local alias for the human preview.
func groupBinding(_ subject:String,_ rule:[String:Any],_ recipient:[String:Any],_ alias:String?)->Bool {
 guard let stored=rule["title"] as? String,stored==subject,
       let display=recipient["display_name"] as? String,!uiName(display).isEmpty else{return false}
 if subject.isEmpty {
  return rule["untitled"] as? Bool==true && display==alias && recipient["alias"] as? String==alias
     && (rule["members"] as? Int ?? 0)>0 && (rule["binding"] as? String)?.count==64
 }
 return rule["untitled"]==nil && display==subject
}
func groupHeader(_ subject:String,_ header:String,_ rowTitle:String)->Bool {
 guard !uiName(header).isEmpty else{return false}
 if subject.isEmpty {return !ownTitle(header) && rowTitle==header}
 return subject==header
}
func valid(_ p:Payload)throws {
 guard Date().timeIntervalSince1970<p.expires_at,p.text.unicodeScalars.count<=4096,
       (p.phone == nil) != (p.group == nil) else{throw Stop.changed}
 if let phone=p.phone {
  guard phone.range(of:"^\\+[1-9][0-9]{6,14}$",options:.regularExpression) != nil else{throw Stop.changed}
 }
 let root=privateRoot(), files=p.files ?? []
 guard files.count<=10,p.file==files.first?.file,p.sha256==files.first?.sha256 else{throw Stop.changed}
 if files.isEmpty && p.text.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty {throw Stop.changed}
 if !files.isEmpty {
  let folder=root.appendingPathComponent("send-spool").appendingPathComponent(p.request_id,isDirectory:true)
  let names=try FileManager.default.contentsOfDirectory(atPath:folder.path)
  guard names.count==files.count,Set(names)==Set(files.map{URL(fileURLWithPath:$0.file).lastPathComponent}) else{throw Stop.changed}
  var size=0
  for item in files {
   let file=URL(fileURLWithPath:item.file).standardizedFileURL
   guard file.deletingLastPathComponent()==folder,file.resolvingSymlinksInPath()==file else{throw Stop.changed}
   let values=try file.resourceValues(forKeys:[.isSymbolicLinkKey,.isRegularFileKey,.fileSizeKey])
   guard values.isSymbolicLink != true,values.isRegularFile==true,let bytes=values.fileSize,bytes<=25*1024*1024 else{throw Stop.changed}
   size+=bytes
   guard size<=50*1024*1024 else{throw Stop.changed}
   let raw=try Data(contentsOf:file)
   guard SHA256.hash(data:raw).map({String(format:"%02x",$0)}).joined()==item.sha256 else{throw Stop.changed}
  }
 }
 var db:OpaquePointer?;guard sqlite3_open_v2(root.appendingPathComponent("state.sqlite3").path,&db,SQLITE_OPEN_READONLY,nil)==SQLITE_OK else{throw Stop.unavailable};defer{sqlite3_close(db)}
 let sql="SELECT c.body,d.body,d.digest,d.expires,d.state,s.state,ct.revision,ct.active,ct.body,s.result FROM config c JOIN wa_sends s ON s.id=? JOIN wa_drafts d ON d.id=s.draft AND d.digest=s.digest LEFT JOIN wa_contacts ct ON ct.id=json_extract(d.body,'$.recipient.contact_id') WHERE c.singleton=1"
 var statement:OpaquePointer?;guard sqlite3_prepare_v2(db,sql,-1,&statement,nil)==SQLITE_OK else{throw Stop.changed};defer{sqlite3_finalize(statement)}
 let transient=unsafeBitCast(-1,to:sqlite3_destructor_type.self);sqlite3_bind_text(statement,1,p.request_id,-1,transient)
 guard sqlite3_step(statement)==SQLITE_ROW else{throw Stop.changed}
 func text(_ index:Int32)->String {guard let ptr=sqlite3_column_text(statement,index) else{return ""};return String(cString:ptr)}
 let config=try JSONSerialization.jsonObject(with:Data(text(0).utf8)) as? [String:Any]
 let body=try JSONSerialization.jsonObject(with:Data(text(1).utf8)) as? [String:Any]
 typealias Dict = [String:Any]
 guard let start=try JSONSerialization.jsonObject(with:Data(text(9).utf8)) as? Dict,
       start["automatic"] as? Bool==p.automatic,
       let recipient=body?["recipient"] as? Dict,let cid=recipient["contact_id"] as? String,
       config?["enabled"] as? Bool==true,config?["generation"] as? String==p.generation,
       text(2)==p.digest,sqlite3_column_double(statement,3)>Date().timeIntervalSince1970,
       text(4)=="sending",text(5)=="sending",let message=body?["text"] as? String,
       message.utf8.elementsEqual(p.text.utf8),let attachments=body?["attachments"] as? [Dict],
       attachments.count==files.count else{throw Stop.changed}
 let policy=config?["wa_send"] as? Dict
 let rule=(policy?["recipients"] as? [String:Dict])?[cid]
 guard rule?["mode"] as? String != "blocked" else{throw Stop.changed}
 if let phone=p.phone {
  let contact=try JSONSerialization.jsonObject(with:Data(text(8).utf8)) as? Dict
  guard sqlite3_column_int(statement,7)==1,text(6)==recipient["revision"] as? String,
        recipient["phone"] as? String==phone,contact?["phone"] as? String==phone else{throw Stop.changed}
 } else {
  let group=(config?["wa_search"] as? [String:Dict])?[cid]
  guard let jid=p.group_id,group?["kind"] as? String=="group",group?["jid"] as? String==jid,
        group?["nonce"] as? String==recipient["revision"] as? String,
        rule?["revision"] as? String==recipient["revision"] as? String,
        let subject=p.group,let pin=rule?["group"] as? Dict,
        groupBinding(subject,pin,recipient,group?["alias"] as? String)
        else{throw Stop.changed}
 }
 var required=Set<String>()
 if !message.isEmpty {required.insert("text")}
 if files.count>1 {required.insert("multiple")}
 for (attachment,item) in zip(attachments,files) {
  guard attachment["sha256"] as? String==item.sha256,
        attachment["name"] as? String==URL(fileURLWithPath:item.file).lastPathComponent else{throw Stop.changed}
  let kind=attachment["kind"] as? String ?? "photo"
  required.insert(kind)
  if kind != "photo" {
   guard let directory=attachment["directory"] as? String,
         let pin=(body?["file_grants"] as? [String:String])?[directory],
         let grant=(policy?["directories"] as? [String:Dict])?[directory],
         grant["epoch"] as? String==pin,(grant["allow"] as? [String])?.contains(kind)==true else{throw Stop.changed}
  }
 }
 if let grant=body?["downloads_generation"] as? String {
  guard (config?["downloads"] as? Dict)?["generation"] as? String==grant else{throw Stop.changed}
 }
 if p.automatic {
  guard let pin=body?["authorization"] as? [String:String],let epoch=pin["epoch"],let permission=pin["permission"],
        policy?["enabled"] as? Bool==true,rule?["mode"] as? String=="auto",
        rule?["revision"] as? String==recipient["revision"] as? String,
        policy?["epoch"] as? String==epoch,rule?["epoch"] as? String==permission,
        required.isSubset(of:Set(rule?["allow"] as? [String] ?? [])) else{throw Stop.changed}
 }
}
var mayHaveSent=false
func attach(_ app:AXUIElement,_ p:Payload,_ file:String)throws->AXUIElement {
 try press(byId(app,"ChatBar_AttachMediaButton"));uiTick()
 try press(byId(app,"WAActionSheetController_Document"))
 guard waitFor({try? byId(app,"open-panel")}) != nil else{throw Stop.unavailable}
 // Go To Folder is used only while the verified file-open sheet exists.
 key(5,flags:[.maskCommand,.maskShift]);uiTick()
 let focused=element(attr(app,kAXFocusedUIElementAttribute))
 guard let field=focused,[kAXTextFieldRole,kAXComboBoxRole].contains(string(field,kAXRoleAttribute)) else{throw Stop.unavailable}
 let files=p.files ?? []
 let path=files.count>1 ? URL(fileURLWithPath:file).deletingLastPathComponent().path : file
 paste(path);guard string(field,kAXValueAttribute)==path else{throw Stop.changed};key(36);uiTick()
 if files.count>1 {
  // Select only the verified request directory. Refuse an incomplete or extra selection.
  let panel=try byId(app,"open-panel")
  let expected=Set(files.map{URL(fileURLWithPath:$0.file).standardizedFileURL.path})
  let rows=walk(panel).filter{string($0,kAXRoleAttribute)==kAXRowRole}
  func paths(_ row:AXUIElement)->Set<String> {
   Set(walk(row).compactMap{(attr($0,kAXURLAttribute) as? URL)?.standardizedFileURL.path})
  }
  let wanted=rows.filter{let urls=paths($0);return urls.count==1 && urls.isSubset(of:expected)}
  guard wanted.count==files.count,Set(wanted.flatMap{paths($0)})==expected,
        let list=element(attr(wanted[0],kAXParentAttribute)),frontmost() else{throw Stop.changed}
  guard AXUIElementSetAttributeValue(list,kAXSelectedRowsAttribute as CFString,wanted as CFArray) == .success,
        let selected=attr(list,kAXSelectedRowsAttribute) as? [AXUIElement],
        selected.count==files.count,Set(selected.flatMap{paths($0)})==expected else{throw Stop.changed}
 }
 try valid(p)
 mayHaveSent=true;try press(byId(app,"OKButton"));uiTick()
 // If this app version ever sends on file selection, no second press is made.
 // The controller records unknown. Production remains gated by real preview QA.
 guard waitFor({()->Bool? in
  let labels=elements(app).filter{string($0,kAXIdentifierAttribute) != "WAMessageBubbleTableViewCell"}.map{label($0)}
  return files.allSatisfy{item in labels.contains(URL(fileURLWithPath:item.file).lastPathComponent)} ? true:nil
 }) != nil else{throw Stop.unavailable}
 let editor=try one(elements(app)){string($0,kAXRoleAttribute)==kAXTextAreaRole&&string($0,kAXIdentifierAttribute) != "ChatBar_ComposerTextView"}
 guard string(editor,kAXValueAttribute).isEmpty else{throw Stop.changed};if !p.text.isEmpty {try setText(editor,p.text)}
 return editor
}

let whatsAppURL=URL(fileURLWithPath:"/Applications/WhatsApp.app",isDirectory:true)
let whatsAppID="net.whatsapp.WhatsApp"
func installed()->Bool {Bundle(url:whatsAppURL)?.bundleIdentifier==whatsAppID}
// The owner identity is supplied by the application's own Profile UI. A title,
// address-book nickname or QR label on its own cannot identify the account.
func uiName(_ s:String)->String {
 let clean=s.unicodeScalars.filter{!CharacterSet(charactersIn:"\u{200e}\u{200f}\u{2066}\u{2067}\u{2068}\u{2069}").contains($0)}
 return String(String.UnicodeScalarView(clean)).split(whereSeparator:{$0.isWhitespace}).joined(separator:" ").lowercased()
}
func accountNumber(_ s:String)->String? {
 let value=uiName(s)
 guard value.range(of:"^\\+ *[1-9][0-9 ,()-]*$",options:.regularExpression) != nil,
       (7...15).contains(digits(value).count) else{return nil}
 return "+"+digits(value)
}
func ownTitle(_ s:String)->Bool {uiName(s)=="moje poznámky (vy)"}
func selfResult(_ name:String,_ results:[String])->Bool {
 let normalized=uiName(name)
 return !normalized.isEmpty && results.count==1 && uiName(results[0])==normalized+" (vy), moje poznámky"
}
func uniquePhone(_ candidates:[String])throws->String {
 let numbers=candidates.filter{$0.contains("+")}
 guard !numbers.isEmpty,let phone=accountNumber(numbers[0]),
       numbers.allSatisfy({accountNumber($0)==phone}) else{throw Stop.ambiguous}
 return phone
}
func desc(_ node:AXUIElement)->String {string(node,kAXDescriptionAttribute)}
func visibleID(_ app:AXUIElement,_ id:String)throws->AXUIElement {
 guard let e=waitFor({frontmost() ? try? byId(app,id):nil}) else{throw Stop.unavailable}
 return e
}
func activeRoots(_ app:AXUIElement)->[AXUIElement] {
 // Catalyst exposes settings and the contact picker as a focused AXSheet.
 // Do not match background contacts in a covered conversation.
 var node=element(attr(app,kAXFocusedUIElementAttribute))
 for _ in 0..<18 {
  guard let current=node else{break}
  if string(current,kAXRoleAttribute)==kAXSheetRole{return [current]}
  node=element(attr(current,kAXParentAttribute))
 }
 if let current=element(attr(app,kAXFocusedWindowAttribute)) {
  let sheets=children(current).filter{string($0,kAXRoleAttribute)==kAXSheetRole}
  return sheets.isEmpty ? [current]:sheets
 }
 return attr(app,kAXWindowsAttribute) as? [AXUIElement] ?? []
}
func controls(_ root:AXUIElement,_ depth:Int=0)->[AXUIElement] {
 if depth>20{return []}
 let id=string(root,kAXIdentifierAttribute)
 if ["ChatListView_TableView","WAMessageBubbleTableViewCell"].contains(id){return []}
 return [root]+(attr(root,kAXChildrenAttribute) as? [AXUIElement] ?? []).prefix(800).flatMap{controls($0,depth+1)}
}
func viewNodes(_ app:AXUIElement)->[AXUIElement] {
 activeRoots(app).flatMap{controls($0)}
}
var checkStage="chat"
func readAccount(_ app:AXUIElement)throws->(String,String) {
 checkStage="settings"
 let profile=try one(viewNodes(app)){string($0,kAXRoleAttribute)==kAXButtonRole && uiName(desc($0))=="vy"}
 try press(profile)
 checkStage="profile"
 // The sheet can expose controls during its transition and replace them
 // before AXPress. Wait for a stable, enabled control without replaying it.
 uiTick();uiTick()
 guard let profileCell=waitFor({()->AXUIElement? in
  guard frontmost(),let cell=try? byId(app,"SettingsView_ProfileCell"),
        attr(cell,kAXEnabledAttribute) as? Bool==true else{return nil}
  uiTick()
  guard let current=try? byId(app,"SettingsView_ProfileCell"),CFEqual(cell,current) else{return nil}
  return current
 }) else{throw Stop.unavailable}
 checkStage="open_profile"
 try press(profileCell)
 checkStage="number"
 uiTick();uiTick()
 let profileName=try visibleID(app,"ProfileView_PushNameCell")
 let name=desc(profileName)
 checkStage="number_field"
 let roots=activeRoots(app)
 guard roots.count==1,string(roots[0],kAXRoleAttribute)==kAXSheetRole else{throw Stop.changed}
 let nodes=controls(roots[0])
 guard !uiName(name).isEmpty,nodes.contains(where:{string($0,kAXIdentifierAttribute)=="ProfileView_logoutCell"})
       else{throw Stop.changed} // profile marker only, never pressed
 let numbers=nodes.filter{string($0,kAXRoleAttribute)==kAXStaticTextRole}.map(desc)
 let phone=try uniquePhone(numbers)
 checkStage="back"
 // Catalyst supplies AXBackButton as a role or subrole, not an identifier.
 let back=try one(nodes){
  let role=string($0,kAXRoleAttribute)
  return (role=="AXBackButton" || role==kAXButtonRole || string($0,kAXSubroleAttribute)=="AXBackButton")
    && uiName(desc($0))=="nastavení"
 }
 try press(back)
 // During the navigation animation Settings can already be visible but
 // its close action is not active yet. Wait for the settled sheet.
 uiTick();uiTick()
 checkStage="settings_close"
 let close=try visibleID(app,"SettingsView_CloseButton")
 guard attr(close,kAXEnabledAttribute) as? Bool==true else{throw Stop.changed}
 // On WhatsApp 26.49 AXPress and AXCancel report success even when this
 // sheet stays open. Send only Escape directly to the owning WhatsApp PID.
 let current=activeRoots(app)
 guard frontmost(),let pid=targetPID,current.count==1,
       let sheet=current.first,string(sheet,kAXRoleAttribute)==kAXSheetRole,
       CFEqual(close,try byId(app,"SettingsView_CloseButton")),
       let down=CGEvent(keyboardEventSource:nil,virtualKey:53,keyDown:true),
       let up=CGEvent(keyboardEventSource:nil,virtualKey:53,keyDown:false),
       frontmost() else{throw Stop.changed}
 down.flags=[];up.flags=[]
 down.postToPid(pid);up.postToPid(pid)
 checkStage="settings_return"
 uiTick();uiTick()
 _=try visibleID(app,"NavigationBar_NewChatButton")
 return (name,phone)
}
func bindSelf(_ app:AXUIElement,expected:String?)throws {
 let original=try byId(app,"NavigationBar_HeaderViewButton")
 guard ownTitle(desc(original)) else{throw Stop.changed}
 let old=string(try byId(app,"ChatBar_ComposerTextView"),kAXValueAttribute)
 let (name,phone)=try readAccount(app)
 guard expected == nil || phone==expected else{throw Stop.changed}
 checkStage="picker"
 try press(visibleID(app,"NavigationBar_NewChatButton"))
 uiTick();uiTick()
 checkStage="picker_search"
 let box=try visibleID(app,"PickerView_SearchBar")
 guard frontmost(),string(box,kAXValueAttribute).isEmpty,
       AXUIElementSetAttributeValue(box,kAXValueAttribute as CFString,phone as CFString) == .success else{throw Stop.changed}
 // Suggested contacts also remain in the accessibility tree. Only count the
 // buttons inside the search result region, never the suggestions underneath.
 func matchingResult()->AXUIElement? {
  guard frontmost(),string(box,kAXValueAttribute)==phone,
        let section=try? one(viewNodes(app),{uiName(desc($0))=="výsledky hledání"}) else{return nil}
  let buttons=walk(section).filter{string($0,kAXRoleAttribute)==kAXButtonRole}
  guard buttons.count==1,string(buttons[0],kAXIdentifierAttribute)=="PickerView_ContactCell",
        selfResult(name,buttons.map(desc)) else{return nil}
  return buttons[0]
 }
 checkStage="result"
 guard waitFor(matchingResult) != nil else{throw Stop.ambiguous}
 uiTick()
 guard let match=matchingResult(),string(box,kAXValueAttribute)==phone else{throw Stop.changed}
 checkStage="selection"
 try press(match)
 guard waitFor({()->Bool? in
  if !frontmost() || viewNodes(app).contains(where:{string($0,kAXIdentifierAttribute)=="PickerView_SearchBar"}){return nil}
  return true
 })==true,ownTitle(desc(try visibleID(app,"NavigationBar_HeaderViewButton"))),
    string(try visibleID(app,"ChatBar_ComposerTextView"),kAXValueAttribute).utf8.elementsEqual(old.utf8)
    else{throw Stop.changed}
 checkStage="info"
 try contactInfo(app,expected:phone,ownName:name)
}
func contactInfo(_ app:AXUIElement,expected:String,ownName:String?=nil)throws {
 let header=desc(try byId(app,"NavigationBar_HeaderViewButton"))
 try press(byId(app,"UIMenuChatListIdentifier"))
 let options=["informace o kontaktu","contact info","contact information"]
 guard let menu=element(attr(app,kAXMenuBarAttribute)),
       let info=waitFor({try? one(walk(menu)){options.contains(norm(string($0,kAXTitleAttribute)))}}) else{throw Stop.unavailable}
 try press(info)
 checkStage="card"
 let identity=try visibleID(app,"contact-info-view-name-number-view")
 let labels=walk(identity).flatMap{[desc($0),string($0,kAXValueAttribute),string($0,kAXTitleAttribute)]}.filter{!$0.isEmpty}
 if let name=ownName {
  guard ownTitle(header),labels.map(uiName).contains(uiName(name)+" (vy)"),
        labels.map(uiName).contains("moje poznámky") else{throw Stop.changed}
  if labels.contains(where:{$0.contains("+")}),try uniquePhone(labels) != expected {throw Stop.changed}
 } else {
  guard !ownTitle(header),try uniquePhone(labels)==expected else{throw Stop.changed}
 }
 checkStage="return"
 try press(visibleID(app,"ContactInfo_CloseButton"))
 guard desc(try visibleID(app,"NavigationBar_HeaderViewButton"))==header else{throw Stop.changed}
}
func checkSelfOnly()throws {
 guard sessionReady(),AXIsProcessTrusted(),installed() else{throw Stop.unavailable}
 let apps=NSRunningApplication.runningApplications(withBundleIdentifier:whatsAppID)
 guard apps.count==1,apps[0].bundleURL?.standardizedFileURL==whatsAppURL else{throw Stop.unavailable}
 let app=AXUIElementCreateApplication(apps[0].processIdentifier)
 targetPID=apps[0].processIdentifier
 guard ownTitle(desc(try byId(app,"NavigationBar_HeaderViewButton"))) else{throw Stop.changed}
 apps[0].activate(options:[])
 guard waitFor({frontmost() ? true:nil})==true else{throw Stop.unavailable}
 try bindSelf(app,expected:nil)
}

func execute(_ p:Payload)throws {
 try valid(p)
 guard sessionReady(),AXIsProcessTrusted(),installed() else{throw Stop.unavailable}
 func runningApp()->NSRunningApplication? {
  let apps=NSRunningApplication.runningApplications(withBundleIdentifier:whatsAppID)
  guard apps.count==1,apps[0].bundleURL?.standardizedFileURL==whatsAppURL else{return nil}
  return apps[0]
 }
 if NSRunningApplication.runningApplications(withBundleIdentifier:whatsAppID).isEmpty {
  NSWorkspace.shared.openApplication(at:whatsAppURL,configuration:.init(),completionHandler:nil)
 }
 guard let running=waitFor(runningApp) else{throw Stop.unavailable}
 try valid(p)
 let app=AXUIElementCreateApplication(running.processIdentifier)
 targetPID=running.processIdentifier
 // Preserve any existing draft rather than replacing it.
 if let composer=try? byId(app,"ChatBar_ComposerTextView"),!string(composer,kAXValueAttribute).isEmpty{throw Stop.changed}
 running.activate(options:[])
 if let phone=p.phone {
  guard let url=URL(string:"whatsapp://send?phone="+digits(phone)) else{throw Stop.changed}
  NSWorkspace.shared.open([url],withApplicationAt:whatsAppURL,configuration:.init(),completionHandler:nil)
 }
 guard waitFor({frontmost() ? true:nil}) == true else{throw Stop.changed}
 if let windows=attr(app,kAXWindowsAttribute) as? [AXUIElement],windows.count==1,
    attr(windows[0],kAXMinimizedAttribute) as? Bool==true {
  guard frontmost(),AXUIElementSetAttributeValue(windows[0],kAXMinimizedAttribute as CFString,kCFBooleanFalse) == .success else{throw Stop.changed}
  uiTick()
 }
 if let jid=p.group_id,let title=p.group {
  // Never pick a chat by title alone. A client hiding group IDs is not supported.
  let row=try one(elements(app)){node in
   guard string(node,kAXRoleAttribute)==kAXRowRole else{return false}
   let subtree=walk(node)
   guard subtree.contains(where:{string($0,kAXIdentifierAttribute)==jid}) else{return false}
   if title.isEmpty {
    // Match the exact group identifier on the row itself, never a message,
    // a guessed list of members or the local alias.
    return string(node,kAXIdentifierAttribute)==jid && !uiName(string(node,kAXTitleAttribute)).isEmpty
   }
   return subtree.contains{string($0,kAXTitleAttribute)==title || string($0,kAXValueAttribute)==title}
  }
  try press(row);uiTick()
 }
 guard waitFor({try? byId(app,"NavigationBar_HeaderViewButton")}) != nil else{throw Stop.unavailable}
 let composer=try byId(app,"ChatBar_ComposerTextView");guard string(composer,kAXValueAttribute).isEmpty else{throw Stop.changed}
 let initial=desc(try byId(app,"NavigationBar_HeaderViewButton"))
 let own=p.phone != nil && ownTitle(initial)
 if let phone=p.phone {
  if own {try bindSelf(app,expected:phone)}
  else {try contactInfo(app,expected:phone)}
 }
 let headerNode=try byId(app,"NavigationBar_HeaderViewButton")
 let header=desc(headerNode)
 guard !norm(header).isEmpty,header==initial else{throw Stop.changed}
 func sameChat()->Bool {
  guard let current=try? byId(app,"NavigationBar_HeaderViewButton") else{return false}
  return CFEqual(current,headerNode) && desc(current)==header
 }
 func verifyGroup()throws {
  if let jid=p.group_id {
   let selected=try one(elements(app)){string($0,kAXRoleAttribute)==kAXRowRole &&
        attr($0,kAXSelectedAttribute) as? Bool==true && walk($0).contains{string($0,kAXIdentifierAttribute)==jid}}
   guard let subject=p.group,groupHeader(subject,header,string(selected,kAXTitleAttribute)),
         !subject.isEmpty || string(selected,kAXIdentifierAttribute)==jid else{throw Stop.changed}
  }
 }
 try verifyGroup()
 let priorCells=elements(app).filter{string($0,kAXIdentifierAttribute)=="WAMessageBubbleTableViewCell"}
 let before=Set(priorCells.map{label($0)})
 try valid(p)
 try verifyGroup()
 let editor:AXUIElement
 if let file=p.file {
  editor=try attach(app,p,file)
 } else {
  editor=try byId(app,"ChatBar_ComposerTextView")
  // Set a single AX value. Never type Return or put the message in a URL.
  guard frontmost(),sameChat(),string(editor,kAXValueAttribute).isEmpty,
        !viewNodes(app).contains(where:{string($0,kAXIdentifierAttribute)=="ChatBar_SendButton"}),
        let focus=element(attr(app,kAXFocusedUIElementAttribute)),CFEqual(editor,focus)
        else{throw Stop.changed}
  guard AXUIElementSetAttributeValue(editor,kAXValueAttribute as CFString,p.text as CFString) == .success
        else{throw Stop.unavailable}
  guard waitFor({string(editor,kAXValueAttribute).utf8.elementsEqual(p.text.utf8) ? true:nil})==true else{throw Stop.changed}
 }
 let send=try one(viewNodes(app)){string($0,kAXRoleAttribute)==kAXButtonRole &&
    (p.file != nil || string($0,kAXIdentifierAttribute)=="ChatBar_SendButton") &&
    ["odeslat","send"].contains(norm(label($0)))}
 guard sameChat() else{throw Stop.changed}
 try valid(p)
 guard let actual=attr(editor,kAXValueAttribute) as? String,actual.utf8.elementsEqual(p.text.utf8),
       sameChat(),
       frontmost() else{throw Stop.changed}
 try verifyGroup()
 mayHaveSent=true
 try press(send) // Sole final Send action. Never repeated.
 let verified=waitFor{()->String? in
  guard frontmost(),sameChat() else{return nil}
  let messages=elements(app).filter{cell in
   string(cell,kAXIdentifierAttribute)=="WAMessageBubbleTableViewCell" &&
    !priorCells.contains(where:{CFEqual($0,cell)})
  }.map{label($0)}
  return proof(messages,before,header,p,own:own)
 }
 guard let status=verified else{throw Stop.unavailable}
 delivery=status
}
var delivery="unknown"
func proof(_ messages:[String],_ before:Set<String>,_ header:String,_ p:Payload,own:Bool=false)->String? {
 guard !own || (p.phone != nil && ownTitle(header)) else{return nil}
 let suffix=", odesláno uživateli "+(own ? "vy":norm(header))
 let names=(p.files ?? []).map{URL(fileURLWithPath:$0.file).lastPathComponent}
 // A status update on an old bubble is not proof of a new send.
 func stable(_ value:String)->String {
  let label=norm(value)
  if let end=label.range(of:suffix,options:.backwards){return String(label[..<end.lowerBound])}
  return label
 }
 let prior=Set(before.map(stable))
 var evidence=[String]()
 var seen=Set<String>()
 var textMatched=p.text.isEmpty
 for message in messages where !prior.contains(stable(message)) {
  // An incoming message can quote a delivery label. Only accept the
  // outgoing message prefix and the exact body in the text-only case.
  if names.isEmpty {
   // WhatsApp's Czech AX description adds LRM before the label and
   // before the body. Never strip or normalize any bytes of the body.
   let prefixes=["Vaše zpráva, ","\u{200e}Vaše zpráva, \u{200e}"]
   guard let prefix=prefixes.map({$0+p.text+","}).first(where:{message.utf8.starts(with:$0.utf8)}) else{continue}
   let rest=String(decoding:message.utf8.dropFirst(prefix.utf8.count),as:UTF8.self)
   guard let comma=rest.firstIndex(of:","),
         uiName(String(rest[..<comma])).range(of:"^([01]?[0-9]|2[0-3]):[0-5][0-9]$",options:.regularExpression) != nil,
         norm(String(rest[comma...])).hasPrefix(suffix+", ") else{continue}
  }
  let s=norm(message)
  let state:String
  if s.hasSuffix(suffix+", přečteno příjemcem"){state="read"}
  else if s.hasSuffix(suffix+", doručeno příjemci") || s.hasSuffix(suffix+", doručeno"){state="delivered"}
  else if s.hasSuffix(suffix+", odesláno"){state="unknown"}
  else{continue}
  let matches=names.filter{message.range(of:$0,options:.literal) != nil}
  if !names.isEmpty && matches.count != 1 {continue}
  if !p.text.isEmpty && message.range(of:p.text,options:.literal) != nil {textMatched=true}
  else if names.isEmpty{continue}
  seen.formUnion(matches)
  evidence.append(state)
 }
 guard textMatched,seen==Set(names),evidence.count==max(names.count,1) else{return nil}
 if evidence.contains("unknown"){return "unknown"}
 return evidence.contains("delivered") ? "delivered":"read"
}
if CommandLine.arguments.count==2 && CommandLine.arguments[1]=="--check-self" {
 do {
  try checkSelfOnly()
  output(["self_verified":true,"sends_performed":0])
 } catch {output(["self_verified":false,"sends_performed":0,"stage":checkStage])}
} else if CommandLine.arguments.contains("--preflight") {
 output(["session_ready":sessionReady(),"can_launch":installed(),"ax_trusted":AXIsProcessTrusted(),"app_installed":FileManager.default.fileExists(atPath:"/Applications/WhatsApp.app"),"sends_performed":0,"app_running":NSRunningApplication.runningApplications(withBundleIdentifier:"net.whatsapp.WhatsApp").count==1,"whatsapp_version":Bundle(path:"/Applications/WhatsApp.app")?.infoDictionary?["CFBundleShortVersionString"] as? String ?? "unknown"])
} else if CommandLine.arguments.count==1 {
 do {
  let input=FileHandle.standardInput.readDataToEndOfFile();guard input.count<=32768 else{throw Stop.changed}
  let p=try JSONDecoder().decode(Payload.self,from:input)
  try execute(p);output(["state":"sent","verified":true,"delivery_status":delivery])
 } catch {
  if mayHaveSent {output(["state":"unknown","error":"UNKNOWN_SEND_STATE","retry_allowed":false])}
  else {output(["state":"failed","send_attempted":false,"retry_allowed":false])}
 }
}
