// Narrow WhatsApp UI adapter. JSON stdin only; no shell, arbitrary app or URL.
// A trusted Python controller commits the no-replay receipt before invocation.
import AppKit
import ApplicationServices
import CryptoKit
import ImageIO
import ScreenCaptureKit
import SQLite3

struct FileItem: Decodable { let file:String, sha256:String }
struct Payload: Decodable {
 let phone:String?, group:String?, group_id:String?, text:String
 let file:String?, sha256:String?, files:[FileItem]?, automatic:Bool
 let expires_at: Double, request_id: String, generation: String, digest: String
 // Optional extra restriction for the local physical acceptance run.
 var self_only:Bool?=nil
}
enum Stop: Error { case unavailable, changed, ambiguous, awaitingHistory }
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
enum AppFocus {case confirmed, noValue, other, unavailable}
func appFocus()->AppFocus {
 guard sessionReady(),let pid=targetPID,pid>0,
       NSWorkspace.shared.frontmostApplication?.processIdentifier==pid else{return .other}
 var raw:CFTypeRef?
 let status=AXUIElementCopyAttributeValue(AXUIElementCreateSystemWide(),kAXFocusedApplicationAttribute as CFString,&raw)
 // On a minimized window AX may return an object alongside a failing status.
 // Never use that object as proof of focus.
 if status == .noValue {return .noValue}
 var actual:pid_t=0
 guard status == .success,let focused=element(raw),AXUIElementGetPid(focused,&actual) == .success,
       actual>0 else{return .unavailable}
 return actual==pid ? .confirmed:.other
}
func frontmost()->Bool {appFocus() == .confirmed}
func press(_ e:AXUIElement)throws {guard frontmost() else{throw Stop.changed};guard AXUIElementPerformAction(e,kAXPressAction as CFString) == .success else{throw Stop.unavailable}}
func uiTick(){
 // NSWorkspace delivers foreground changes on the main run loop.
 RunLoop.current.run(until:Date(timeIntervalSinceNow:0.25))
}
func waitFor<T>(_ predicate:()->T?)->T? {for _ in 0..<24{if let v=predicate(){return v};uiTick()};return nil}
func key(_ code:CGKeyCode,flags:CGEventFlags=[]){guard frontmost() else{return};let source=CGEventSource(stateID:.combinedSessionState);for down in [true,false]{let e=CGEvent(keyboardEventSource:source,virtualKey:code,keyDown:down);e?.flags=flags;e?.post(tap:.cghidEventTap)}}
@discardableResult
func paste(_ text:String,stillFocused:()->Bool={true})->Bool {
 guard frontmost() else{return false}
 let board=NSPasteboard.general
 let original=board.changeCount
 let old=board.pasteboardItems?.map{item -> [NSPasteboard.PasteboardType:Data] in var saved:[NSPasteboard.PasteboardType:Data]=[:];for type in item.types{saved[type]=item.data(forType:type)};return saved} ?? []
 guard stillFocused(),board.changeCount==original else{return false}
 board.prepareForNewContents(with:.currentHostOnly)
 let ready=board.setString(text,forType:.string),count=board.changeCount
 defer {
  if board.changeCount==count{board.prepareForNewContents(with:.currentHostOnly);let items=old.map{saved -> NSPasteboardItem in let i=NSPasteboardItem();for(type,data)in saved{i.setData(data,forType:type)};return i};board.writeObjects(items)}
 }
 guard ready,stillFocused(),board.changeCount==count else{return false}
 key(9,flags:.maskCommand);Thread.sleep(forTimeInterval:0.3)
 return board.changeCount==count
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
// The local draft selects the transport. No request parameter or filename
// can turn a group, document, video or batch into a single photo paste.
func clipboardPhoto(_ phone:String?,_ kinds:[String])->Bool {
 phone != nil && kinds==["photo"]
}
@discardableResult
func valid(_ p:Payload)throws->Bool {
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
  if kind != "photo" || attachment["directory"] as? String == "chatgpt" {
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
 return clipboardPhoto(p.phone,attachments.map{$0["kind"] as? String ?? "photo"})
}
var mayHaveSent=false
// The document preview replaces the chat, including its header. A display
// name alone cannot stand in for the previously verified phone or group ID.
func previewRecipient(_ phone:String?,_ header:String,_ chips:[String])->Bool {
 guard let phone=phone,accountNumber(phone)==phone,chips.count==1 else{return false}
 if ownTitle(header){return uiName(chips[0])=="vy"}
 return !uiName(header).isEmpty && accountNumber(chips[0])==phone
}
func previewBinding(_ phone:String?,_ header:String,_ chips:[String],
                    _ expected:[String],_ shown:[String])->Bool {
 previewRecipient(phone,header,chips) && !expected.isEmpty && Set(expected).count==expected.count &&
 shown.count==expected.count && Set(expected.map{Data($0.utf8)})==Set(shown.map{Data($0.utf8)})
}
struct DocumentPreview:Equatable {
 let window:AXUIElement,chip:AXUIElement,editor:AXUIElement,send:AXUIElement
 let photo:AXUIElement?
 static func ==(a:Self,b:Self)->Bool {
  CFEqual(a.window,b.window) && CFEqual(a.chip,b.chip) &&
  CFEqual(a.editor,b.editor) && CFEqual(a.send,b.send) && a.photo==b.photo
 }
}
func readPreview(_ app:AXUIElement,_ window:AXUIElement,_ header:String,_ p:Payload,
                 _ caption:String,photo:Bool=false)throws->DocumentPreview {
 guard frontmost(),let windows=attr(app,kAXWindowsAttribute) as? [AXUIElement],windows.count==1,
       CFEqual(windows[0],window),attr(window,kAXMinimizedAttribute) as? Bool==false,
       [kAXMainWindowAttribute,kAXFocusedWindowAttribute].allSatisfy({key in
        element(attr(app,key)).map{CFEqual($0,window)}==true
       }) else{throw Stop.changed}
 let roots=activeRoots(app)
 guard roots.count==1,CFEqual(roots[0],window) else{throw Stop.changed}
 let nodes=controls(window)
 func find(_ id:String,_ role:String)throws->AXUIElement {
  let node=try one(nodes){string($0,kAXIdentifierAttribute)==id}
  guard string(node,kAXRoleAttribute)==role else{throw Stop.changed}
  return node
 }
 let chip=try find("WAMultiSendBottomBarView_AudienceSelector_ContactChip",kAXButtonRole)
 let send=try find("WAMultiSendBottomBarView_SendButton",kAXButtonRole)
 let editor=try find("CaptionBar_TextView",kAXTextAreaRole)
 let back=try find("MultiSend_BackButton",kAXButtonRole)
 let files=nodes.filter{string($0,kAXRoleAttribute)==kAXStaticTextRole}
 let image:AXUIElement?
 if photo {
  // Only the single fileURL paste may use this layout. A label alone is
  // insufficient: the caller must also compare the rendered photo twice.
  let picture=try one(nodes){uiName(desc($0))=="fotka"}
  let count=try one(nodes){uiName(desc($0))=="1 mediální soubor."}
  guard p.files?.count==1,previewRecipient(p.phone,header,[desc(chip)]),
        string(picture,kAXRoleAttribute)=="AXGenericElement",
        [picture,count].allSatisfy({element(attr($0,kAXWindowAttribute))==window}),
        files.allSatisfy({CFEqual($0,count)}) else{throw Stop.changed}
  image=picture
 } else {
  let expected=(p.files ?? []).map{URL(fileURLWithPath:$0.file).lastPathComponent}
  guard previewBinding(p.phone,header,[desc(chip)],expected,files.map(desc)) else{throw Stop.changed}
  image=nil
 }
 guard !nodes.contains(where:{string($0,kAXIdentifierAttribute)=="NavigationBar_HeaderViewButton"}),
       nodes.filter({string($0,kAXRoleAttribute)==kAXTextAreaRole}).count==1,
       ([chip,editor,send,back]+files).allSatisfy({node in
        attr(node,kAXEnabledAttribute) as? Bool==true &&
        element(attr(node,kAXWindowAttribute)).map{CFEqual($0,window)}==true
       }),["odeslat","send"].contains(uiName(label(send))),
       let value=editorValue(editor),value.utf8.elementsEqual(caption.utf8),frontmost() else{throw Stop.changed}
 return DocumentPreview(window:window,chip:chip,editor:editor,send:send,photo:image)
}
// A file panel has its own search field. Only a *new* nested Go To sheet
// and its exact, focused path editor are eligible for the single paste.
func sheet(_ parent:AXUIElement,_ id:String)throws->AXUIElement? {
 // A lost Accessibility response must not count as a dismissed dialog.
 guard var nodes=attr(parent,kAXChildrenAttribute) as? [AXUIElement] else{throw Stop.unavailable}
 for sheet in attr(parent,"AXSheets") as? [AXUIElement] ?? [] where !nodes.contains(sheet){nodes.append(sheet)}
 let sheets=nodes.filter{string($0,kAXRoleAttribute)==kAXSheetRole}
 guard let first=sheets.first else{return nil}
 guard sheets.count==1,string(first,kAXIdentifierAttribute)==id else{throw Stop.ambiguous}
 return first
}
func panelButton(_ panel:AXUIElement,_ id:String)throws->AXUIElement {
 let button=try one(children(panel)){string($0,kAXIdentifierAttribute)==id}
 guard string(button,kAXRoleAttribute)==kAXButtonRole,attr(button,kAXEnabledAttribute) as? Bool==true else{throw Stop.changed}
 return button
}
func pathEditor(_ app:AXUIElement,_ dialog:AXUIElement)throws->AXUIElement? {
 let inputs=children(dialog).filter{string($0,kAXIdentifierAttribute)=="PathTextField"}
 guard let field=inputs.first else{return nil}
 guard inputs.count==1,string(field,kAXRoleAttribute)==kAXTextFieldRole else{throw Stop.ambiguous}
 guard attr(field,kAXEnabledAttribute) as? Bool==true,attr(field,kAXFocusedAttribute) as? Bool==true,
       element(attr(app,kAXFocusedUIElementAttribute))==field else{return nil}
 return field
}
func enterAttachmentPath<Field:Equatable>(_ path:String,focused:()throws->Field?,
                                        write:(Field)throws->Void,read:(Field)->String?,
                                        confirm:(Field)throws->Void,tick:()->Void=uiTick)throws {
 checkStage="attachment_path_dialog"
 let field=try stableChat(focused,tick:tick)
 guard try focused()==field else{throw Stop.changed}
 checkStage="attachment_path_value"
 try write(field)
 func matches()throws->Bool? {
  guard try focused()==field else{throw Stop.changed}
  return read(field)?.utf8.elementsEqual(path.utf8)==true ? true:nil
 }
 _=try stableChat(matches,tick:tick)
 guard try matches()==true else{throw Stop.changed}
 checkStage="attachment_path_confirm"
 try confirm(field)
}

func cancelAttachmentPanel<Dialog:Equatable>(owned:Dialog?,current:()throws->Dialog?,
                                            close:(Dialog)throws->Void,cancel:()throws->Void,
                                            tick:()->Void=uiTick)throws {
 if let dialog=try current() {
  guard dialog==owned else{throw Stop.changed}
  try close(dialog)
  _=try stableChat({()->Bool? in
   guard let next=try current() else{return true}
   guard next==dialog else{throw Stop.changed}
   return nil
  },tick:tick)
 }
 guard try current()==nil else{throw Stop.changed}
 try cancel()
}

func attach(_ app:AXUIElement,_ p:Payload,_ file:String,_ chat:ChatSurface)throws->(AXUIElement,DocumentPreview?) {
 checkStage="attachment_busy"
 guard let window=element(attr(chat.header,kAXWindowAttribute)),
       element(attr(chat.composer,kAXWindowAttribute))==window,
       try sheet(window,"open-panel")==nil else{throw Stop.changed}
 checkStage="attachment_panel"
 try press(byId(app,"ChatBar_AttachMediaButton"));uiTick()
 try press(byId(app,"WAActionSheetController_Document"))
 func currentPanel()throws->AXUIElement? {
  guard frontmost(),attr(app,kAXWindowsAttribute) as? [AXUIElement]==[window] else{throw Stop.changed}
  return try sheet(window,"open-panel")
 }
 let panel=try stableChat(currentPanel)
 var ownedDialog:AXUIElement?,ownedEditor:AXUIElement?
 func nested()throws->AXUIElement? {
  guard try currentPanel()==panel else{throw Stop.changed}
  return try sheet(panel,"GoToWindow")
 }
 // On macOS the Go To sheet's CloseButton clears the text, leaving the
 // sheet open. Escape is safe only while our exact path editor still has
 // focus. Never dismiss any UI after the effect boundary.
 defer {
  if !mayHaveSent {
   try? cancelAttachmentPanel(owned:ownedDialog,current:nested,close:{dialog in
    guard let editor=ownedEditor,try nested()==dialog,
          try pathEditor(app,dialog)==editor,frontmost() else{throw Stop.changed}
    key(53)
   },cancel:{try press(panelButton(panel,"CancelButton"))})
  }
 }
 guard try nested()==nil else{throw Stop.changed}
 checkStage="attachment_path_dialog"
 key(5,flags:[.maskCommand,.maskShift])
 func focused()throws->AXUIElement? {
  guard let dialog=try nested() else{return nil}
  if let pinned=ownedDialog,dialog != pinned {throw Stop.changed}
  ownedDialog=dialog
  guard let field=try pathEditor(app,dialog) else{return nil}
  if let pinned=ownedEditor,field != pinned {throw Stop.changed}
  ownedEditor=field
  return field
 }
 let files=p.files ?? []
 let path=files.count>1 ? URL(fileURLWithPath:file).deletingLastPathComponent().path : file
 try enterAttachmentPath(path,focused:focused,write:{field in
  // macOS may remember an earlier path. Do not append to an old value.
  if let old=attr(field,kAXValueAttribute) as? String,!old.isEmpty,
     string(field,kAXSelectedTextAttribute) != old {
   var range=CFRange(location:0,length:old.utf16.count)
   guard let all=AXValueCreate(.cfRange,&range),try focused()==field,
         AXUIElementSetAttributeValue(field,kAXSelectedTextRangeAttribute as CFString,all) == .success,
         string(field,kAXSelectedTextAttribute)==old else{throw Stop.changed}
  }
  guard paste(path,stillFocused:{(try? focused())==field}) else{throw Stop.changed}
 },read:{attr($0,kAXValueAttribute) as? String},confirm:{field in
  guard try focused()==field,string(field,kAXValueAttribute).utf8.elementsEqual(path.utf8) else{throw Stop.changed}
  key(36)
 })
 _=try stableChat({()->Bool? in
  guard let dialog=try nested() else{return true}
  guard dialog==ownedDialog else{throw Stop.changed}
  return nil
 })
 checkStage="attachment_selection"
 if files.count>1 {
  // Select only the verified request directory. Refuse an incomplete or extra selection.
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
 let open=try stableChat({()->AXUIElement? in
  guard try nested()==nil else{throw Stop.changed}
  return try? panelButton(panel,"OKButton")
 })
 checkStage="attachment_revalidate"
 try valid(p)
 guard try nested()==nil,try panelButton(panel,"OKButton")==open else{throw Stop.changed}
 mayHaveSent=true;try press(open);uiTick()
 // If this app version ever sends on file selection, no second press is made.
 // The controller records unknown. Production remains gated by real preview QA.
 guard waitFor({()->Bool? in
  let labels=elements(app).filter{string($0,kAXIdentifierAttribute) != "WAMessageBubbleTableViewCell"}.map{label($0)}
  return files.allSatisfy{item in labels.contains(URL(fileURLWithPath:item.file).lastPathComponent)} ? true:nil
 }) != nil else{throw Stop.unavailable}
 if (try? byId(app,"NavigationBar_HeaderViewButton"))==nil {
  let preview=try stableChat({try readPreview(app,window,chat.title,p,"")})
  if !p.text.isEmpty {try setText(preview.editor,p.text)}
  return (preview.editor,preview)
 }
 let editor=try one(elements(app)){string($0,kAXRoleAttribute)==kAXTextAreaRole&&string($0,kAXIdentifierAttribute) != "ChatBar_ComposerTextView"}
 guard editorValue(editor)=="" else{throw Stop.changed};if !p.text.isEmpty {try setText(editor,p.text)}
 return (editor,nil)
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
// A deep link can briefly leave the old header in the AX tree, then
// remove the entire chat while WhatsApp loads the destination. Wait only
// on reads. Never repeat navigation, attachment selection or Send.
struct ChatSurface:Equatable {
 let header:AXUIElement,composer:AXUIElement,title:String
 static func ==(a:Self,b:Self)->Bool {
  a.title==b.title && CFEqual(a.header,b.header) && CFEqual(a.composer,b.composer)
 }
}
func stableChat<T:Equatable>(_ sample:()throws->T?,tick:()->Void=uiTick)throws->T {
 var previous:T?
 for _ in 0..<24 {
  let current=try sample()
  if let current=current,previous==current{return current}
  previous=current
  tick()
 }
 throw Stop.unavailable
}
// Catalyst reports AXError.noValue for an empty WhatsApp editor. Require
// an independent zero character count before treating this as empty.
func editorValue(_ status:AXError,_ value:String?,_ count:Int?)->String? {
 if status == .success,let value=value {
  if value.isEmpty,let count=count,count != 0{return nil}
  return value
 }
 return status == .noValue && value==nil && count==0 ? "":nil
}
func editorValue(_ node:AXUIElement)->String? {
 var raw:CFTypeRef?
 let status=AXUIElementCopyAttributeValue(node,kAXValueAttribute as CFString,&raw)
 let count=(attr(node,kAXNumberOfCharactersAttribute) as? NSNumber)?.intValue
 return editorValue(status,raw as? String,count)
}
func readyChat(_ app:AXUIElement)throws->ChatSurface {
 try stableChat({
  guard frontmost() else{throw Stop.changed}
  guard let h=try? byId(app,"NavigationBar_HeaderViewButton"),
        let c=try? byId(app,"ChatBar_ComposerTextView"),
        let value=editorValue(c) else{return nil}
  guard value.isEmpty,frontmost() else{throw Stop.changed}
  let title=desc(h)
  guard !norm(title).isEmpty else{return nil}
  return ChatSurface(header:h,composer:c,title:title)
 })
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
func canRestoreWindow(_ focus:AppFocus,active:Bool,owned:Bool,soleMinimized:Bool)->Bool {
 active && owned && soleMinimized && (focus == .confirmed || focus == .noValue)
}
func activateChat(_ running:NSRunningApplication,_ app:AXUIElement)throws {
 checkStage="activation"
 guard sessionReady(),running.processIdentifier==targetPID,
       running.bundleURL?.standardizedFileURL==whatsAppURL,
       running.bundleIdentifier==whatsAppID else{throw Stop.changed}
 running.activate(options:[])
 guard waitFor({running.isActive && NSWorkspace.shared.frontmostApplication?.processIdentifier==targetPID ? true:nil})==true
       else{throw Stop.unavailable}
 // A minimized WhatsApp can be the active app without any focused window.
 // Restore only its own known window. No clicks, typing or navigation until
 // both the system and Accessibility confirm the foreground PID again.
 if let windows=attr(app,kAXWindowsAttribute) as? [AXUIElement],windows.count==1,
    attr(windows[0],kAXMinimizedAttribute) as? Bool==true {
  checkStage="window_restore"
  let window=windows[0]
  var pid:pid_t=0
  let owned=AXUIElementGetPid(window,&pid) == .success && pid==targetPID && pid>0
  guard let current=attr(app,kAXWindowsAttribute) as? [AXUIElement],current.count==1,
        CFEqual(current[0],window),string(window,kAXRoleAttribute)==kAXWindowRole,
        !children(window).contains(where:{string($0,kAXRoleAttribute)==kAXSheetRole}),
        canRestoreWindow(appFocus(),active:running.isActive && attr(app,kAXFrontmostAttribute) as? Bool==true,
                         owned:owned,soleMinimized:attr(window,kAXMinimizedAttribute) as? Bool==true),
        AXUIElementSetAttributeValue(window,kAXMinimizedAttribute as CFString,kCFBooleanFalse) == .success,
        waitFor({attr(window,kAXMinimizedAttribute) as? Bool==false ? true:nil})==true else{throw Stop.changed}
 }
 guard waitFor({frontmost() ? true:nil})==true else{throw Stop.unavailable}
 checkStage="chat"
}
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
struct SelfRow:Equatable {
 let row:AXUIElement,button:AXUIElement
 static func ==(a:Self,b:Self)->Bool {CFEqual(a.row,b.row) && CFEqual(a.button,b.button)}
}
// One action only. A successful AXPress alone does not establish a selection.
func selectOnce(pressRow:()throws->Void,focus:()->AppFocus=appFocus,
                pickerOpen:()->Bool,tick:()->Void=uiTick)throws {
 checkStage="selection_focus"
 guard focus() == .confirmed else{throw Stop.changed}
 do {try pressRow()}
 catch Stop.changed {throw Stop.changed}
 catch {checkStage="selection_rejected";throw error}
 var stillOpen=false
 for _ in 0..<24 {
  let state=focus()
  if state == .other {checkStage="selection_focus";throw Stop.changed}
  stillOpen=state == .confirmed
  if stillOpen && !pickerOpen(){return}
  tick()
 }
 checkStage=stillOpen ? "selection_no_effect":"selection_focus"
 throw Stop.unavailable
}
func bindSelf(_ app:AXUIElement,expected:String?)throws {
 let original=try byId(app,"NavigationBar_HeaderViewButton")
 guard ownTitle(desc(original)),editorValue(try byId(app,"ChatBar_ComposerTextView"))=="" else{throw Stop.changed}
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
 func matchingResult()throws->SelfRow? {
  guard frontmost() else{checkStage="selection_focus";throw Stop.changed}
  guard let current=try? byId(app,"PickerView_SearchBar"),CFEqual(box,current),
        string(box,kAXValueAttribute)==phone,
        let section=try? one(viewNodes(app),{uiName(desc($0))=="výsledky hledání"}) else{return nil}
  let buttons=walk(section).filter{string($0,kAXRoleAttribute)==kAXButtonRole}
  guard buttons.count==1,string(buttons[0],kAXIdentifierAttribute)=="PickerView_ContactCell",
        selfResult(name,buttons.map(desc)),
        let row=element(attr(buttons[0],kAXParentAttribute)),string(row,kAXRoleAttribute)==kAXGroupRole,
        string(row,kAXIdentifierAttribute)=="PickerView_ContactCell",
        walk(section).contains(where:{CFEqual($0,row)}),
        [row,buttons[0]].allSatisfy({attr($0,kAXEnabledAttribute) as? Bool==true &&
                                     attr($0,"AXVisible") as? Bool==true}) else{return nil}
  return SelfRow(row:row,button:buttons[0])
 }
 checkStage="result"
 let match=try stableChat(matchingResult)
 guard string(box,kAXValueAttribute)==phone else{throw Stop.changed}
 // Catalyst exposes a nested button that can acknowledge a press without
 // changing the chat. The containing contact row performs the selection.
 try selectOnce(pressRow:{try press(match.row)},pickerOpen:{
  viewNodes(app).contains(where:{string($0,kAXIdentifierAttribute)=="PickerView_SearchBar"})
 })
 checkStage="selection_return"
 guard ownTitle(try readyChat(app).title) else{throw Stop.changed}
 checkStage="info"
 try contactInfo(app,expected:phone,ownName:name)
 checkStage="chat"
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
 try activateChat(apps[0],app)
 guard ownTitle(try readyChat(app).title) else{throw Stop.changed}
 try bindSelf(app,expected:nil)
}

// Snapshot all representations in memory. Never restore over a newer copy.
func withLocalItem<T>(_ board:NSPasteboard,_ item:NSPasteboardItem,ready:()->Bool,
                      use:(_ unchanged:()->Bool)throws->T)throws->T {
 guard ready() else{throw Stop.changed}
 let original=board.changeCount
 var saved=[NSPasteboardItem]()
 for previous in board.pasteboardItems ?? [] {
  let snapshot=NSPasteboardItem()
  for type in previous.types {
   guard let data=previous.data(forType:type),snapshot.setData(data,forType:type) else{throw Stop.unavailable}
  }
  saved.append(snapshot)
 }
 guard item.setData(Data(),forType:NSPasteboard.PasteboardType("org.nspasteboard.TransientType")),
       item.setData(Data(),forType:NSPasteboard.PasteboardType("org.nspasteboard.ConcealedType")) else{throw Stop.unavailable}
 guard ready(),board.changeCount==original else{throw Stop.changed}
 var written=board.prepareForNewContents(with:.currentHostOnly)
 defer {
  if board.changeCount==written {
   board.prepareForNewContents(with:.currentHostOnly)
   if !saved.isEmpty {board.writeObjects(saved)}
  }
 }
 guard board.writeObjects([item]) else{throw Stop.unavailable}
 written=board.changeCount
 guard board.pasteboardItems?.count==1,ready(),board.changeCount==written else{throw Stop.changed}
 return try use({board.changeCount==written})
}
// Target only the verified process. Never send Return or a global Cmd+V.
func pasteKeys(_ pid:pid_t)throws->()->Void {
 guard let down=CGEvent(keyboardEventSource:nil,virtualKey:9,keyDown:true),
       let up=CGEvent(keyboardEventSource:nil,virtualKey:9,keyDown:false) else{throw Stop.unavailable}
 down.flags = .maskCommand;up.flags = .maskCommand
 return {down.postToPid(pid);up.postToPid(pid)}
}
// AXValue alone may not notify the WhatsApp text editor.
func pasteMessage(_ text:String, into editor:AXUIElement, sameChat:()->Bool)throws {
 guard let pid=targetPID else{throw Stop.unavailable}
 let post=try pasteKeys(pid),board=NSPasteboard.general,plain=NSPasteboardItem()
 func ready()->Bool {
  guard sameChat(),frontmost(),let focus=element(attr(AXUIElementCreateApplication(pid),kAXFocusedUIElementAttribute)),
        CFEqual(focus,editor),string(editor,kAXValueAttribute).isEmpty else{return false}
  return true
 }
 guard plain.setString(text,forType:.string) else{throw Stop.unavailable}
 try withLocalItem(board,plain,ready:ready){unchanged in
  guard board.string(forType:.string)?.utf8.elementsEqual(text.utf8)==true,unchanged() else{throw Stop.changed}
  post()
  guard waitFor({string(editor,kAXValueAttribute).utf8.elementsEqual(text.utf8) ? true:nil})==true
        else{throw Stop.changed}
 }
}

func pastePhotoOnce<T>(_ board:NSPasteboard,_ url:URL,ready:()->Bool,revalidate:()throws->Void,
                       post:()->Void,preview:()throws->T?,tick:()->Void=uiTick)throws->T where T:Equatable {
 checkStage="attachment_clipboard"
 let item=NSPasteboardItem()
 guard !mayHaveSent,url.isFileURL,item.setString(url.absoluteString,forType:.fileURL) else{throw Stop.changed}
 return try withLocalItem(board,item,ready:ready){unchanged in
  guard let pasted=board.pasteboardItems?.first,!pasted.types.contains(.string),
        pasted.string(forType:.fileURL)?.utf8.elementsEqual(url.absoluteString.utf8)==true,
        let urls=board.readObjects(forClasses:[NSURL.self],options:[.urlReadingFileURLsOnly:true]) as? [URL],
        urls.count==1,urls[0].path.utf8.elementsEqual(url.path.utf8) else{throw Stop.changed}
  try revalidate()
  guard ready(),unchanged() else{throw Stop.changed}
  // Paste may itself have an effect. Never retry or fall back to the picker.
  mayHaveSent=true
  checkStage="clipboard_preview"
  post()
  return try stableChat({
   guard unchanged() else{throw Stop.changed}
   return try preview()
  },tick:tick)
 }
}

// The only pixels sampled are the preview in the already bound WhatsApp
// window. No display capture, permission prompts, temporary files or OCR.
func axFrame(_ node:AXUIElement)throws->CGRect {
 var point=CGPoint.zero,size=CGSize.zero
 guard let p=attr(node,kAXPositionAttribute),CFGetTypeID(p)==AXValueGetTypeID(),
       let s=attr(node,kAXSizeAttribute),CFGetTypeID(s)==AXValueGetTypeID(),
       AXValueGetValue(unsafeBitCast(p,to:AXValue.self),.cgPoint,&point),
       AXValueGetValue(unsafeBitCast(s,to:AXValue.self),.cgSize,&size),
       point.x.isFinite,point.y.isFinite,size.width.isFinite,size.height.isFinite,
       size.width>0,size.height>0 else{throw Stop.changed}
 return CGRect(origin:point,size:size)
}

struct PhotoReference {
 let width:Int,height:Int
 let pixels:[UInt8]
 static func render(_ image:CGImage,_ w:Int,_ h:Int)throws->[UInt8] {
  var bytes=[UInt8](repeating:0,count:w*h*4)
  try bytes.withUnsafeMutableBytes { ptr in
   guard let rgb=CGColorSpace(name:CGColorSpace.sRGB),
         let context=CGContext(data:ptr.baseAddress,width:w,height:h,bitsPerComponent:8,
           bytesPerRow:w*4,space:rgb,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)
         else{throw Stop.unavailable}
   context.interpolationQuality = .high
   context.draw(image,in:CGRect(x:0,y:0,width:w,height:h))
  }
  return bytes
 }
 init(_ data:Data,_ digest:String)throws {
  guard data.count<=25*1024*1024,SHA256.hash(data:data).map({String(format:"%02x",$0)}).joined()==digest,
        let source=CGImageSourceCreateWithData(data as CFData,nil),CGImageSourceGetCount(source)==1,
        let meta=CGImageSourceCopyPropertiesAtIndex(source,0,nil) as? [String:Any],
        let w=meta[kCGImagePropertyPixelWidth as String] as? Int,
        let h=meta[kCGImagePropertyPixelHeight as String] as? Int,
        (96...8192).contains(w),(96...8192).contains(h),w*h<=16000000,
        (meta[kCGImagePropertyOrientation as String] as? Int ?? 1)==1,
        let image=CGImageSourceCreateImageAtIndex(source,0,nil),image.width==w,image.height==h
        else{throw Stop.changed}
  width=w;height=h
  let (x,y)=Self.sampleSize(w,h)
  pixels=try Self.render(image,x,y)
  guard stride(from:3,to:pixels.count,by:4).allSatisfy({pixels[$0]==255}) else{throw Stop.changed}
 }
 static func sampleSize(_ w:Int,_ h:Int)->(Int,Int) {
  let divisor=max(1,(max(w,h)+511)/512)
  return (w/divisor,h/divisor)
 }
 func crop(window:CGRect,photo:CGRect)throws->CGRect {
  guard window.contains(photo),photo.width>=96,photo.height>=96 else{throw Stop.changed}
  // The client centers the photo at natural size or fits it down. Never
  // search the surrounding chat for a matching thumbnail.
  let scale=min(1,photo.width/CGFloat(width),photo.height/CGFloat(height))
  let w=CGFloat(width)*scale,h=CGFloat(height)*scale
  guard min(w,h)>=96 else{throw Stop.changed}
  return CGRect(x:photo.midX-window.minX-w/2,y:photo.midY-window.minY-h/2,width:w,height:h)
 }
 func matches(_ image:CGImage)throws->Bool {
  let (w,h)=Self.sampleSize(width,height)
  guard w>=48,h>=48,min(image.width,image.height)>=96,
        abs(Double(image.width)*Double(height)/Double(image.height*width)-1)<0.012 else{return false}
  let seen=try Self.render(image,w,h)
  // Compare all channels and every tile. A matching dominant color or a
  // nearly blank preview is not an identity check.
  var error=0,outliers=0
  var sums=[Int](repeating:0,count:3),squares=sums
  for top in stride(from:0,to:h,by:16) {
   for left in stride(from:0,to:w,by:16) {
    var local=0,n=0
    for y in top..<min(top+16,h) {
     for x in left..<min(left+16,w) {
      let offset=(y*w+x)*4
      guard seen[offset+3]==255 else{return false}
      for channel in 0..<3 {
       let a=Int(pixels[offset+channel]),b=Int(seen[offset+channel]),delta=abs(a-b)
       sums[channel]+=a;squares[channel]+=a*a
       local+=delta;n+=1
       if delta>30 {outliers+=1}
      }
     }
    }
    guard local<=18*n else{return false}
    error+=local
   }
  }
  let count=w*h
  return error<=8*count*3 && outliers*100<=count*3 &&
    (0..<3).contains{squares[$0]*count-sums[$0]*sums[$0]>=100*count*count}
 }
}

// Synchronous command-line adapter. Deliver callbacks on the main run loop;
// an expired read never initiates another capture or any UI action.
func captureValue<T>(_ request:(@escaping (T?)->Void)->Void)throws->T {
 var done=false,value:T?
 request {result in DispatchQueue.main.async{value=result;done=true}}
 let deadline=ProcessInfo.processInfo.systemUptime+2
 while !done && ProcessInfo.processInfo.systemUptime<deadline {
  RunLoop.current.run(until:Date(timeIntervalSinceNow:0.01))
 }
 guard done,let value=value else{throw Stop.unavailable}
 return value
}
// A half-point source origin can make ScreenCaptureKit rescale the entire
// image and pad it with transparent columns. Capture whole points and cut
// back to the AX rectangle in backing pixels, without searching for a match.
@available(macOS 14.0,*)
struct PhotoCapture {
 let config=SCStreamConfiguration()
 let pixels:CGRect
 init(crop:CGRect,window:CGSize,scale:CGFloat)throws {
  let source=crop.integral
  guard scale>=1,scale<=4,scale.rounded()==scale,
        crop.width>=96,crop.height>=96,
        CGRect(origin:.zero,size:window).contains(source),
        source.width*scale<=8192,source.height*scale<=8192,
        source.width*source.height*scale*scale<=16000000 else{throw Stop.changed}
  let left=((crop.minX-source.minX)*scale).rounded()
  let top=((crop.minY-source.minY)*scale).rounded()
  let right=((crop.maxX-source.minX)*scale).rounded()
  let bottom=((crop.maxY-source.minY)*scale).rounded()
  pixels=CGRect(x:left,y:top,width:right-left,height:bottom-top)
  config.showsCursor=false
  config.ignoreShadowsSingleWindow=true
  config.colorSpaceName=CGColorSpace.sRGB
  config.sourceRect=source
  config.width=Int(source.width*scale)
  config.height=Int(source.height*scale)
 }
 func extract(_ image:CGImage)throws->CGImage {
  guard image.width==config.width,image.height==config.height,
        let photo=image.cropping(to:pixels),
        photo.width==Int(pixels.width),photo.height==Int(pixels.height) else{throw Stop.changed}
  return photo
 }
}
func checkPicture(_ preview:DocumentPreview,_ reference:PhotoReference,
                  stillBound:()throws->Bool)throws {
 guard #available(macOS 14.0,*),let pid=targetPID,let photo=preview.photo,
       CGPreflightScreenCaptureAccess(),frontmost() else{throw Stop.unavailable}
 let frame=try axFrame(preview.window),area=try axFrame(photo)
 let crop=try reference.crop(window:frame,photo:area)
 let content:SCShareableContent=try captureValue {reply in
  SCShareableContent.getExcludingDesktopWindows(true,onScreenWindowsOnly:true){list,error in
   reply(error==nil ? list:nil)
  }
 }
 let windows=content.windows.filter{$0.owningApplication?.processID==pid && $0.windowLayer==0 && $0.isOnScreen}
 guard windows.count==1,windows[0].frame==frame,windows[0].owningApplication?.bundleIdentifier==whatsAppID,
       try stillBound(),try axFrame(photo)==area,try axFrame(preview.window)==frame else{throw Stop.changed}
 let filter=SCContentFilter(desktopIndependentWindow:windows[0])
 let capture=try PhotoCapture(crop:crop,window:frame.size,scale:CGFloat(filter.pointPixelScale))
 let image:CGImage=try captureValue {reply in
  SCScreenshotManager.captureImage(contentFilter:filter,configuration:capture.config){image,error in
   reply(error==nil ? image:nil)
  }
 }
 guard try reference.matches(capture.extract(image)),
       try stillBound(),try axFrame(photo)==area,try axFrame(preview.window)==frame,frontmost()
       else{throw Stop.changed}
}

func attachPhoto(_ app:AXUIElement,_ p:Payload,_ file:String,_ chat:ChatSurface,
                 reference:PhotoReference,sameChat:()->Bool)throws->DocumentPreview {
 checkStage="attachment_clipboard_focus"
 guard let pid=targetPID,let window=element(attr(chat.header,kAXWindowAttribute)),
       element(attr(chat.composer,kAXWindowAttribute))==window else{throw Stop.changed}
 func ready()->Bool {
  guard frontmost(),sameChat(),attr(app,kAXWindowsAttribute) as? [AXUIElement]==[window],
        element(attr(app,kAXFocusedWindowAttribute))==window,
        (try? byId(app,"ChatBar_ComposerTextView"))==chat.composer,
        editorValue(chat.composer)=="",!viewNodes(app).contains(where:{
         ["ChatBar_SendButton","CaptionBar_TextView","WAMultiSendBottomBarView_SendButton"].contains(string($0,kAXIdentifierAttribute))
        }) else{return false}
  do{return try sheet(window,"open-panel")==nil} catch{return false}
 }
 func focused()->Bool {element(attr(app,kAXFocusedUIElementAttribute))==chat.composer}
 guard ready() else{throw Stop.changed}
 if !focused() {
  _=AXUIElementSetAttributeValue(chat.composer,kAXFocusedAttribute as CFString,kCFBooleanTrue)
 }
 guard waitFor({focused() ? true:nil})==true else{throw Stop.changed}
 let post=try pasteKeys(pid)
 let bound=try pastePhotoOnce(.general,URL(fileURLWithPath:file),ready:{ready() && focused() && frontmost()},
  revalidate:{guard try valid(p) else{throw Stop.changed}},post:post,preview:{()->DocumentPreview? in
   guard frontmost() else{throw Stop.changed}
   return try? readPreview(app,window,chat.title,p,"",photo:true)
  })
 try checkPicture(bound,reference){try readPreview(app,window,chat.title,p,"",photo:true)==bound}
 checkStage="clipboard_caption"
 guard try valid(p),try readPreview(app,window,chat.title,p,"",photo:true)==bound else{throw Stop.changed}
 if !p.text.isEmpty {
  guard AXUIElementSetAttributeValue(bound.editor,kAXValueAttribute as CFString,p.text as CFString) == .success
        else{throw Stop.changed}
 }
 guard try readPreview(app,window,chat.title,p,p.text,photo:true)==bound else{throw Stop.changed}
 return bound
}

// Some Catalyst versions expose delivery only in the selected conversation's
// last-message preview. A preview alone (or an old row changing status) never
// proves a send. For direct text require an independent, fresh outgoing row.
struct DirectReceipt {
 let store:String, chat:Int64, last:Int64
 static func read(_ p:Payload, since:DirectReceipt?=nil, after:Double=0)->DirectReceipt? {
  guard let phone=p.phone,p.group==nil,p.file==nil,!p.text.isEmpty else{return nil}
  let path=FileManager.default.homeDirectoryForCurrentUser
   .appendingPathComponent("Library/Group Containers/group.net.whatsapp.WhatsApp.shared/ChatStorage.sqlite").path
  for suffix in ["","-wal","-shm"] {
   if (try? FileManager.default.destinationOfSymbolicLink(atPath:path+suffix)) != nil{return nil}
  }
  var db:OpaquePointer?
  defer{sqlite3_close(db)}
  guard sqlite3_open_v2(path,&db,SQLITE_OPEN_READONLY,nil)==SQLITE_OK,
        sqlite3_exec(db,"PRAGMA trusted_schema=OFF; PRAGMA query_only=ON; BEGIN",nil,nil,nil)==SQLITE_OK else{return nil}
  let sql="""
   SELECT z.Z_UUID,c.Z_PK,COALESCE((SELECT MAX(Z_PK) FROM ZWAMESSAGE),0)
   FROM ZWACHATSESSION c CROSS JOIN Z_METADATA z WHERE c.ZCONTACTJID=?
   AND c.ZSESSIONTYPE=0 AND c.ZREMOVED=0 AND c.ZHIDDEN=0 AND c.ZGROUPINFO IS NULL LIMIT 2
   """
  let copy=unsafeBitCast(-1,to:sqlite3_destructor_type.self)
  var s:OpaquePointer?
  defer{sqlite3_finalize(s)}
  guard sqlite3_prepare_v2(db,sql,-1,&s,nil)==SQLITE_OK,
        sqlite3_bind_text(s,1,digits(phone)+"@s.whatsapp.net",-1,copy)==SQLITE_OK,
        sqlite3_step(s)==SQLITE_ROW,let uuid=sqlite3_column_text(s,0) else{return nil}
  let snapshot=DirectReceipt(store:String(cString:uuid),chat:sqlite3_column_int64(s,1),last:sqlite3_column_int64(s,2))
  guard !snapshot.store.isEmpty,sqlite3_step(s)==SQLITE_DONE else{return nil}
  guard let since=since else{return snapshot}
  guard since.store==snapshot.store,since.chat==snapshot.chat,since.last<snapshot.last else{return nil}
  let query="""
   SELECT ZTEXT,ZMESSAGEDATE,ZSENTDATE,ZMESSAGEERRORSTATUS,ZMESSAGESTATUS,length(ZSTANZAID)
   FROM ZWAMESSAGE WHERE Z_PK>? AND ZCHATSESSION=? AND ZISFROMME=1 AND ZMESSAGETYPE=0
   AND ZTEXT=? COLLATE BINARY LIMIT 2
   """
  var row:OpaquePointer?
  defer{sqlite3_finalize(row)}
  guard sqlite3_prepare_v2(db,query,-1,&row,nil)==SQLITE_OK,
        sqlite3_bind_int64(row,1,since.last)==SQLITE_OK,sqlite3_bind_int64(row,2,since.chat)==SQLITE_OK,
        sqlite3_bind_text(row,3,p.text,Int32(p.text.utf8.count),copy)==SQLITE_OK,
        sqlite3_step(row)==SQLITE_ROW,
        sqlite3_column_int(row,5)>0,sqlite3_column_type(row,3)==SQLITE_INTEGER,
        sqlite3_column_int(row,3)==0,sqlite3_column_int(row,4)>0 else{return nil}
  let now=Date.timeIntervalSinceReferenceDate
  let created=sqlite3_column_double(row,1),sent=sqlite3_column_double(row,2)
  guard created>=after-1,created<=now+1,sent>=after-1,sent<=now+1,sqlite3_step(row)==SQLITE_DONE else{return nil}
  return snapshot
 }
}
func selectedPreview(_ app:AXUIElement,_ header:String)->String? {
 guard let window=element(attr(app,kAXFocusedWindowAttribute)),
       let list=try? one(walk(window),{string($0,kAXIdentifierAttribute)=="ChatListView_TableView"}) else{return nil}
 let selected=walk(list).filter{attr($0,kAXSelectedAttribute) as? Bool==true && !desc($0).isEmpty}
 guard !selected.isEmpty,selected.allSatisfy({desc($0)==header}) else{return nil}
 let values=Set(selected.map{string($0,kAXValueAttribute)}.filter{!$0.isEmpty})
 return values.count==1 ? values.first:nil
}
func previewProof(_ latest:String,_ prior:String,_ header:String,_ p:Payload,own:Bool)->String? {
 guard !prior.isEmpty,latest != prior,p.phone != nil,p.file==nil else{return nil}
 // The list can omit the second LRM. Insert just that UI prefix marker.
 func marked(_ s:String)->String {
  let prefix="\u{200e}Vaše zpráva, "
  if s.utf8.starts(with:(prefix+p.text+",").utf8) {
   return prefix+"\u{200e}"+String(s.dropFirst(prefix.count))
  }
  return s
 }
 return proof([marked(latest)],[marked(prior)],header,p,own:own)
}

var confirmedPhotoPress:[String:Any]?
func execute(_ p:Payload)throws {
 let useClipboard=try valid(p)
 guard sessionReady(),AXIsProcessTrusted(),installed() else{throw Stop.unavailable}
 let picture:PhotoReference?
 if useClipboard {
  checkStage="attachment_picture"
  guard #available(macOS 14.0,*),CGPreflightScreenCaptureAccess(),
        let file=p.file,let digest=p.sha256 else{throw Stop.unavailable}
  picture=try PhotoReference(Data(contentsOf:URL(fileURLWithPath:file)),digest)
 } else {picture=nil}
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
 if p.file != nil {
  // A prior interrupted picker belongs to the user. Never navigate through it.
  checkStage="attachment_busy"
  for window in attr(app,kAXWindowsAttribute) as? [AXUIElement] ?? [] {
   guard try sheet(window,"open-panel")==nil else{throw Stop.changed}
   if useClipboard && controls(window).contains(where:{
    ["CaptionBar_TextView","WAMultiSendBottomBarView_SendButton"].contains(string($0,kAXIdentifierAttribute))
   }) {throw Stop.changed}
  }
  checkStage="chat"
 }
 // Preserve any existing draft rather than replacing it.
 if let composer=try? byId(app,"ChatBar_ComposerTextView"),!string(composer,kAXValueAttribute).isEmpty{throw Stop.changed}
 let selfOnly=p.self_only==true
 if selfOnly {
  guard p.phone != nil,p.file==nil || useClipboard,p.automatic,ownTitle(desc(try byId(app,"NavigationBar_HeaderViewButton"))) else{throw Stop.changed}
 }
 try activateChat(running,app)
 if !selfOnly,let phone=p.phone {
  guard let url=URL(string:"whatsapp://send?phone="+digits(phone)) else{throw Stop.changed}
  NSWorkspace.shared.open([url],withApplicationAt:whatsAppURL,configuration:.init(),completionHandler:nil)
 }
 guard waitFor({frontmost() ? true:nil}) == true else{throw Stop.changed}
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
 let initial=try readyChat(app).title
 let own=p.phone != nil && ownTitle(initial)
 guard !selfOnly || own else{throw Stop.changed}
 if let phone=p.phone {
  if own {try bindSelf(app,expected:phone)}
  else {try contactInfo(app,expected:phone)}
 }
 let bound=try readyChat(app)
 let headerNode=bound.header
 let header=bound.title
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
 func bubbles()->[AXUIElement] {
  guard let table=try? byId(app,"ChatMessagesTableView") else{return []}
  return walk(table).filter{string($0,kAXIdentifierAttribute)=="WAMessageBubbleTableViewCell"}
 }
 let priorCells=bubbles()
 let priorPreview=p.phone != nil && p.file==nil ? selectedPreview(app,header):nil
 let before=Set(priorCells.map{label($0)})
 try valid(p)
 try verifyGroup()
 let editor:AXUIElement
 let preview:DocumentPreview?
 if let file=p.file {
  guard frontmost(),sameChat(),CFEqual(bound.composer,try byId(app,"ChatBar_ComposerTextView")),
        editorValue(bound.composer)=="" else{throw Stop.changed}
  if let picture=picture {
   let photo=try attachPhoto(app,p,file,bound,reference:picture,sameChat:sameChat)
   (editor,preview)=(photo.editor,photo)
  } else {
   (editor,preview)=try attach(app,p,file,bound)
  }
 } else {
  preview=nil
  editor=try byId(app,"ChatBar_ComposerTextView")
  guard frontmost(),sameChat(),string(editor,kAXValueAttribute).isEmpty,
        !viewNodes(app).contains(where:{string($0,kAXIdentifierAttribute)=="ChatBar_SendButton"}) else{throw Stop.changed}
  func focused()->Bool {
   guard let focus=element(attr(app,kAXFocusedUIElementAttribute)) else{return false}
   return CFEqual(editor,focus)
  }
  if !focused() {
   _=AXUIElementSetAttributeValue(editor,kAXFocusedAttribute as CFString,kCFBooleanTrue)
  }
  guard waitFor({focused() ? true:nil})==true,frontmost(),sameChat(),string(editor,kAXValueAttribute).isEmpty
        else{throw Stop.changed}
  try pasteMessage(p.text,into:editor,sameChat:sameChat)
 }
 guard let send=waitFor({try? one(viewNodes(app)){string($0,kAXRoleAttribute)==kAXButtonRole &&
    (p.file != nil || string($0,kAXIdentifierAttribute)=="ChatBar_SendButton") &&
    attr($0,kAXEnabledAttribute) as? Bool==true && ["odeslat","send"].contains(norm(label($0)))}}) else{throw Stop.changed}
 let baseline=priorPreview != nil ? DirectReceipt.read(p):nil
 if selfOnly && !useClipboard && baseline==nil {throw Stop.changed}
 func boundTarget()throws->Bool {
  guard let preview=preview else{return sameChat()}
  guard CFEqual(send,preview.send) else{return false}
  return try readPreview(app,preview.window,header,p,p.text,photo:useClipboard)==preview
 }
 guard try boundTarget() else{throw Stop.changed}
 if let picture=picture {
  guard let preview=preview else{throw Stop.changed}
  try checkPicture(preview,picture,stillBound:boundTarget)
 }
 try valid(p)
 guard let actual=editorValue(editor),actual.utf8.elementsEqual(p.text.utf8),
       try boundTarget(),
       frontmost() else{throw Stop.changed}
 try verifyGroup()
 let pressed=Date.timeIntervalSinceReferenceDate
 if useClipboard {checkStage="clipboard_send"}
 mayHaveSent=true
 try press(send) // Sole final Send action. Never repeated.
 if useClipboard {
  // Only Python with a fresh, authorized history record can confirm a photo.
  confirmedPhotoPress=["at":pressed+kCFAbsoluteTimeIntervalSince1970,
                       "request_id":p.request_id,"sha256":p.sha256 ?? ""]
  _=waitFor{frontmost() && sameChat() ? true:nil}
  throw Stop.awaitingHistory
 }
 let verified=waitFor{()->String? in
  guard frontmost(),sameChat() else{return nil}
  let messages=bubbles().filter{cell in !priorCells.contains(where:{CFEqual($0,cell)})}.map{label($0)}
  if let status=proof(messages,before,header,p,own:own){return status}
  guard let baseline=baseline,let prior=priorPreview,
        let bar=try? byId(app,"ChatBar_ComposerTextView"),string(bar,kAXValueAttribute).isEmpty,
        !viewNodes(app).contains(where:{string($0,kAXIdentifierAttribute)=="ChatBar_SendButton"}),
        let latest=selectedPreview(app,header),let status=previewProof(latest,prior,header,p,own:own),
        DirectReceipt.read(p,since:baseline,after:pressed) != nil,frontmost(),sameChat() else{return nil}
  return status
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
 var status:[String:Any]=["session_ready":sessionReady(),"can_launch":installed(),
  "ax_trusted":AXIsProcessTrusted(),"app_installed":FileManager.default.fileExists(atPath:whatsAppURL.path),
  "sends_performed":0,"app_running":NSRunningApplication.runningApplications(withBundleIdentifier:whatsAppID).count==1,
  "whatsapp_version":Bundle(url:whatsAppURL)?.infoDictionary?["CFBundleShortVersionString"] as? String ?? "unknown"]
 if URL(fileURLWithPath:CommandLine.arguments[0]).lastPathComponent=="whatsapp-sender-photo" {
  if #available(macOS 14.0,*) {status["photo_capture_ready"]=CGPreflightScreenCaptureAccess()}
  else {status["photo_capture_ready"]=false}
 }
 output(status)
} else if CommandLine.arguments.count==1 {
 do {
  let input=FileHandle.standardInput.readDataToEndOfFile();guard input.count<=32768 else{throw Stop.changed}
  let p=try JSONDecoder().decode(Payload.self,from:input)
  try execute(p);output(["state":"sent","verified":true,"delivery_status":delivery])
 } catch {
  if mayHaveSent {
   var reply:[String:Any]=["state":"unknown","error":"UNKNOWN_SEND_STATE","retry_allowed":false]
   if ["clipboard_preview","clipboard_caption","clipboard_send"].contains(checkStage){reply["stage"]=checkStage}
   if let pressed=confirmedPhotoPress {reply["photo_press"]=pressed}
   output(reply)
  }
  else {output(["state":"failed","send_attempted":false,"retry_allowed":false,"stage":checkStage])}
 }
}
