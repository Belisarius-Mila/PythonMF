// Narrow WhatsApp UI adapter. JSON stdin only; no shell, arbitrary app or URL.
// A trusted Python controller commits the no-replay receipt before invocation.
import AppKit
import ApplicationServices
import CryptoKit
import SQLite3

struct Payload: Decodable {
 let phone: String, text: String, file: String, sha256: String
 let expires_at: Double, request_id: String, generation: String, digest: String
}
enum Stop: Error { case unavailable, changed, ambiguous }
func output(_ value:[String:Any]) { if let d=try? JSONSerialization.data(withJSONObject:value,options:[.sortedKeys]) { print(String(decoding:d,as:UTF8.self)) } }
func attr(_ e:AXUIElement,_ key:String)->CFTypeRef? {var v:CFTypeRef?;guard AXUIElementCopyAttributeValue(e,key as CFString,&v) == .success else{return nil};return v}
func string(_ e:AXUIElement,_ key:String)->String {attr(e,key) as? String ?? ""}
func norm(_ s:String)->String {s.unicodeScalars.filter{!CharacterSet.controlCharacters.contains($0) && !CharacterSet(charactersIn:"\u{200e}\u{200f}\u{202a}\u{202b}\u{202c}").contains($0)}.map(String.init).joined().replacingOccurrences(of:"_",with:" ").split(whereSeparator:{$0.isWhitespace}).joined(separator:" ").lowercased()}
func label(_ e:AXUIElement)->String { [kAXTitleAttribute,kAXDescriptionAttribute,kAXValueAttribute].map{string(e,$0)}.filter{!$0.isEmpty}.joined(separator:" ") }
func children(_ e:AXUIElement)->[AXUIElement] {(attr(e,kAXChildrenAttribute) as? [AXUIElement] ?? []) + (attr(e,"AXSheets") as? [AXUIElement] ?? [])}
func walk(_ e:AXUIElement,depth:Int=0)->[AXUIElement] {if depth>20{return []};var result=[e];for child in children(e).prefix(800){result+=walk(child,depth:depth+1);if result.count>12000{break}};return result}
func element(_ value:CFTypeRef?)->AXUIElement? {guard let value=value,CFGetTypeID(value)==AXUIElementGetTypeID() else{return nil};return unsafeBitCast(value,to:AXUIElement.self)}
func elements(_ app:AXUIElement)->[AXUIElement] {var roots=attr(app,kAXWindowsAttribute) as? [AXUIElement] ?? [];if let menu=element(attr(app,kAXMenuBarAttribute)){roots.append(menu)};return roots.flatMap{walk($0)}}
func one(_ list:[AXUIElement],_ test:(AXUIElement)->Bool)throws->AXUIElement {let values=list.filter(test);guard values.count==1 else{throw Stop.ambiguous};return values[0]}
func byId(_ app:AXUIElement,_ id:String)throws->AXUIElement {try one(elements(app)){string($0,kAXIdentifierAttribute)==id}}
var targetPID:pid_t? = nil
func frontmost()->Bool {
 guard let pid=targetPID,NSWorkspace.shared.frontmostApplication?.processIdentifier==pid,
       let focused=element(attr(AXUIElementCreateSystemWide(),kAXFocusedApplicationAttribute)) else{return false}
 var actual:pid_t=0;guard AXUIElementGetPid(focused,&actual) == .success else{return false};return actual==pid
}
func press(_ e:AXUIElement)throws {guard frontmost() else{throw Stop.changed};guard AXUIElementPerformAction(e,kAXPressAction as CFString) == .success else{throw Stop.unavailable}}
func uiTick(){Thread.sleep(forTimeInterval:0.25)}
func waitFor<T>(_ predicate:()->T?)->T? {for _ in 0..<24{if let v=predicate(){return v};uiTick()};return nil}
func key(_ code:CGKeyCode,flags:CGEventFlags=[]){guard frontmost() else{return};let source=CGEventSource(stateID:.combinedSessionState);for down in [true,false]{let e=CGEvent(keyboardEventSource:source,virtualKey:code,keyDown:down);e?.flags=flags;e?.post(tap:.cghidEventTap)}}
func paste(_ text:String){
 guard frontmost() else{return}
 let board=NSPasteboard.general
 let old=board.pasteboardItems?.map{item -> [NSPasteboard.PasteboardType:Data] in var saved:[NSPasteboard.PasteboardType:Data]=[:];for type in item.types{saved[type]=item.data(forType:type)};return saved} ?? []
 board.clearContents();board.setString(text,forType:.string);let count=board.changeCount
 key(9,flags:.maskCommand);Thread.sleep(forTimeInterval:0.3)
 if board.changeCount==count{board.clearContents();let items=old.map{saved -> NSPasteboardItem in let i=NSPasteboardItem();for(type,data)in saved{i.setData(data,forType:type)};return i};board.writeObjects(items)}
}
func setText(_ e:AXUIElement,_ value:String)throws {
 guard frontmost() else{throw Stop.changed}
 if AXUIElementSetAttributeValue(e,kAXValueAttribute as CFString,value as CFString) != .success {
  guard AXUIElementSetAttributeValue(e,kAXFocusedAttribute as CFString,kCFBooleanTrue) == .success else{throw Stop.unavailable};paste(value)
 }
 guard string(e,kAXValueAttribute)==value else{throw Stop.changed}
}
func digits(_ s:String)->String{s.filter{$0.isNumber}}
func privateRoot()->URL {URL(fileURLWithPath:CommandLine.arguments[0]).standardizedFileURL.deletingLastPathComponent().deletingLastPathComponent()}
func valid(_ p:Payload)throws {
 guard Date().timeIntervalSince1970<p.expires_at,p.phone.range(of:"^\\+[1-9][0-9]{6,14}$",options:.regularExpression) != nil,p.text.count<=4096 else{throw Stop.changed}
 let root=privateRoot(), file=URL(fileURLWithPath:p.file).standardizedFileURL
 guard file.deletingLastPathComponent().lastPathComponent==p.request_id,file.deletingLastPathComponent().deletingLastPathComponent()==root.appendingPathComponent("send-spool") else{throw Stop.changed}
 let values=try file.resourceValues(forKeys:[.isSymbolicLinkKey,.isRegularFileKey,.fileSizeKey])
 guard values.isSymbolicLink != true,values.isRegularFile==true,(values.fileSize ?? Int.max)<=25*1024*1024,file.resolvingSymlinksInPath()==file else{throw Stop.changed}
 let raw=try Data(contentsOf:file);guard SHA256.hash(data:raw).map({String(format:"%02x",$0)}).joined()==p.sha256 else{throw Stop.changed}
 var db:OpaquePointer?;guard sqlite3_open_v2(root.appendingPathComponent("state.sqlite3").path,&db,SQLITE_OPEN_READONLY,nil)==SQLITE_OK else{throw Stop.unavailable};defer{sqlite3_close(db)}
 let sql="SELECT c.body,d.body,d.digest,d.expires,d.state,s.state,ct.revision,ct.active,ct.body FROM config c JOIN wa_sends s ON s.id=? JOIN wa_drafts d ON d.id=s.draft JOIN wa_contacts ct ON ct.id=json_extract(d.body,'$.recipient.contact_id') WHERE c.singleton=1"
 var statement:OpaquePointer?;guard sqlite3_prepare_v2(db,sql,-1,&statement,nil)==SQLITE_OK else{throw Stop.changed};defer{sqlite3_finalize(statement)}
 let transient=unsafeBitCast(-1,to:sqlite3_destructor_type.self);sqlite3_bind_text(statement,1,p.request_id,-1,transient)
 guard sqlite3_step(statement)==SQLITE_ROW else{throw Stop.changed}
 func text(_ index:Int32)->String {guard let ptr=sqlite3_column_text(statement,index) else{return ""};return String(cString:ptr)}
 let config=try JSONSerialization.jsonObject(with:Data(text(0).utf8)) as? [String:Any]
 let body=try JSONSerialization.jsonObject(with:Data(text(1).utf8)) as? [String:Any]
 let contact=try JSONSerialization.jsonObject(with:Data(text(8).utf8)) as? [String:Any]
 let recipient=body?["recipient"] as? [String:Any]
 guard config?["enabled"] as? Bool==true,config?["generation"] as? String==p.generation,
 text(2)==p.digest,sqlite3_column_double(statement,3)>Date().timeIntervalSince1970,
 text(4)=="sending",text(5)=="sending",text(6)==recipient?["revision"] as? String,
 sqlite3_column_int(statement,7)==1,recipient?["phone"] as? String==p.phone,
 contact?["phone"] as? String==p.phone,body?["text"] as? String==p.text else{throw Stop.changed}
}
func execute(_ p:Payload)throws {
 try valid(p)
 guard AXIsProcessTrusted(),NSWorkspace.shared.isFilePackage(atPath:"/Applications/WhatsApp.app") else{throw Stop.unavailable}
 let apps=NSRunningApplication.runningApplications(withBundleIdentifier:"net.whatsapp.WhatsApp")
 guard apps.count==1 else{throw Stop.unavailable}
 let running=apps[0], app=AXUIElementCreateApplication(running.processIdentifier)
 targetPID=running.processIdentifier
 // Preserve any existing draft rather than replacing it.
 if let composer=try? byId(app,"ChatBar_ComposerTextView"),!string(composer,kAXValueAttribute).isEmpty{throw Stop.changed}
 guard let url=URL(string:"whatsapp://send?phone="+digits(p.phone)) else{throw Stop.changed}
 running.activate(options:[]);guard NSWorkspace.shared.open(url) else{throw Stop.unavailable}
 guard waitFor({frontmost() ? true:nil}) == true else{throw Stop.changed}
 guard waitFor({try? byId(app,"NavigationBar_HeaderViewButton")}) != nil else{throw Stop.unavailable}
 let composer=try byId(app,"ChatBar_ComposerTextView");guard string(composer,kAXValueAttribute).isEmpty else{throw Stop.changed}
 // Read the actual phone in Contact Info; a matching display name is insufficient.
 try press(byId(app,"UIMenuChatListIdentifier"));uiTick()
 let info=try one(elements(app)){["informace o kontaktu","contact info","contact information"].contains(norm(string($0,kAXTitleAttribute)))}
 try press(info)
 guard let identity=waitFor({try? byId(app,"contact-info-view-name-number-view")}) else{throw Stop.unavailable}
 let numbers=walk(identity).map{label($0)}.filter{$0.contains("+")}.map{digits($0)}.filter{!$0.isEmpty}
 guard Set(numbers)==Set([digits(p.phone)]) else{throw Stop.changed}
 try press(byId(app,"ContactInfo_CloseButton"));uiTick()
 let header=string(try byId(app,"NavigationBar_HeaderViewButton"),kAXDescriptionAttribute)
 let before=Set(elements(app).filter{string($0,kAXIdentifierAttribute)=="WAMessageBubbleTableViewCell"}.map{label($0)})
 try valid(p);try press(byId(app,"ChatBar_AttachMediaButton"));uiTick()
 try press(byId(app,"WAActionSheetController_Document"))
 guard waitFor({try? byId(app,"open-panel")}) != nil else{throw Stop.unavailable}
 // Go To Folder is used only while the verified file-open sheet exists.
 key(5,flags:[.maskCommand,.maskShift]);uiTick()
 let focused=element(attr(app,kAXFocusedUIElementAttribute))
 guard let field=focused,[kAXTextFieldRole,kAXComboBoxRole].contains(string(field,kAXRoleAttribute)) else{throw Stop.unavailable}
 paste(p.file);guard string(field,kAXValueAttribute)==p.file else{throw Stop.changed};key(36);uiTick()
 try valid(p);try press(byId(app,"OKButton"));uiTick()
 // If this app version ever sends on file selection, no second press is made.
 // The controller records unknown. Production remains gated by real preview QA.
 guard waitFor({elements(app).contains{label($0).contains(URL(fileURLWithPath:p.file).lastPathComponent)} ? true:nil}) != nil else{throw Stop.unavailable}
 let editor=try one(elements(app)){string($0,kAXRoleAttribute)==kAXTextAreaRole&&string($0,kAXIdentifierAttribute) != "ChatBar_ComposerTextView"}
 guard string(editor,kAXValueAttribute).isEmpty else{throw Stop.changed};try setText(editor,p.text)
 let send=try one(elements(app)){string($0,kAXRoleAttribute)==kAXButtonRole&&["odeslat","send"].contains(norm(label($0)))}
 guard string(try byId(app,"NavigationBar_HeaderViewButton"),kAXDescriptionAttribute)==header else{throw Stop.changed}
 try valid(p);try press(send) // Sole final Send action. Never repeated.
 let verified=waitFor{()->Bool? in
  let messages=elements(app).filter{string($0,kAXIdentifierAttribute)=="WAMessageBubbleTableViewCell"}.map{label($0)}
  return messages.contains{message in
   let s=norm(message)
   let recipient=norm(header)
   let verifiedSuffix=[", odesláno uživateli "+recipient+", doručeno příjemci",", odesláno uživateli "+recipient+", přečteno příjemcem"]
   return !before.contains(message) && message.contains(URL(fileURLWithPath:p.file).lastPathComponent) && message.contains(p.text) && verifiedSuffix.contains(where:s.hasSuffix)
  } ? true:nil
 }
 guard verified==true else{throw Stop.unavailable}
}
if CommandLine.arguments.contains("--preflight") {
 output(["ax_trusted":AXIsProcessTrusted(),"app_installed":FileManager.default.fileExists(atPath:"/Applications/WhatsApp.app"),"sends_performed":0,"app_running":NSRunningApplication.runningApplications(withBundleIdentifier:"net.whatsapp.WhatsApp").count==1,"whatsapp_version":Bundle(path:"/Applications/WhatsApp.app")?.infoDictionary?["CFBundleShortVersionString"] as? String ?? "unknown"])
} else {
 do {
  let input=FileHandle.standardInput.readDataToEndOfFile();guard input.count<=32768 else{throw Stop.changed}
  let p=try JSONDecoder().decode(Payload.self,from:input)
  try execute(p);output(["state":"sent","verified":true])
 } catch {output(["state":"unknown","error":"UNKNOWN_SEND_STATE","retry_allowed":false])}
}
