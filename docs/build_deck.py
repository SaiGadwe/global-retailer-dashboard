from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

NAVY=RGBColor(0x0B,0x15,0x33); PANEL=RGBColor(0x14,0x24,0x4A); PANEL_LT=RGBColor(0x1B,0x30,0x5C)
CYAN=RGBColor(0x2E,0xD6,0xF0); CYAN_DK=RGBColor(0x17,0x9A,0xB5); WHITE=RGBColor(0xFF,0xFF,0xFF)
BODY=RGBColor(0xD7,0xE2,0xF2); MUTED=RGBColor(0x9F,0xB4,0xD1); HEADROW=RGBColor(0x1E,0x5F,0x7E)
ROWALT=RGBColor(0x11,0x20,0x42); GREEN=RGBColor(0x55,0xD6,0x9A); AMBER=RGBColor(0xFF,0xC8,0x5C)
FONT="Calibri"; SW,SH=13.333,7.5
prs=Presentation(); prs.slide_width=Inches(SW); prs.slide_height=Inches(SH); BLANK=prs.slide_layouts[6]

def _norm(runs,bold):
    if isinstance(runs,str): return [(runs,bold)]
    out=[]
    for r in runs:
        out.append((r,bold) if isinstance(r,str) else tuple(r))
    return out

def _set_runs(p,runs,size,color,bold,align):
    p.alignment=align
    for txt,b in _norm(runs,bold):
        r=p.add_run(); r.text=txt
        r.font.name=FONT; r.font.size=Pt(size); r.font.bold=b; r.font.color.rgb=color

def _parse(item):
    if isinstance(item,str): return [item],{}
    if isinstance(item,tuple):
        if len(item)==2 and isinstance(item[1],dict): return item[0],item[1]
        if len(item)==2 and isinstance(item[1],bool): return [item],{}
        return list(item),{}
    if isinstance(item,list): return item,{}
    return [str(item)],{}

def txbox(slide,x,y,w,h,paras,size=12,color=BODY,bold=False,align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP,spacing=1.0,space_after=2):
    tb=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=tb.text_frame
    tf.word_wrap=True; tf.vertical_anchor=anchor
    tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=Emu(0)
    for i,item in enumerate(paras):
        runs,kw=_parse(item); p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        _set_runs(p,runs,kw.get("size",size),kw.get("color",color),kw.get("bold",bold),kw.get("align",align))
        p.line_spacing=kw.get("spacing",spacing); p.space_after=Pt(kw.get("space_after",space_after))
    return tb

def rect(slide,x,y,w,h,fill=PANEL,line=None,line_w=0.75,shape=MSO_SHAPE.ROUNDED_RECTANGLE,radius=0.08):
    r=slide.shapes.add_shape(shape,Inches(x),Inches(y),Inches(w),Inches(h))
    if shape==MSO_SHAPE.ROUNDED_RECTANGLE and len(r.adjustments)>0: r.adjustments[0]=radius
    if fill is None: r.fill.background()
    else: r.fill.solid(); r.fill.fore_color.rgb=fill
    if line is None: r.line.fill.background()
    else: r.line.color.rgb=line; r.line.width=Pt(line_w)
    r.shadow.inherit=False; return r

def shape_text(r,paras,size=11,color=BODY,bold=False,align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE,spacing=1.0,m=0.06):
    tf=r.text_frame; tf.word_wrap=True; tf.vertical_anchor=anchor
    tf.margin_left=tf.margin_right=Inches(m); tf.margin_top=tf.margin_bottom=Inches(0.03)
    for i,item in enumerate(paras):
        runs,kw=_parse(item); p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        _set_runs(p,runs,kw.get("size",size),kw.get("color",color),kw.get("bold",bold),kw.get("align",align))
        p.line_spacing=kw.get("spacing",spacing); p.space_after=Pt(kw.get("space_after",1))
    return r

def add_slide():
    s=prs.slides.add_slide(BLANK)
    r=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,prs.slide_width,prs.slide_height)
    r.fill.solid(); r.fill.fore_color.rgb=NAVY; r.line.fill.background(); r.shadow.inherit=False
    return s

def header(slide,num,title,subtitle=None):
    rect(slide,0,0,SW,0.92,fill=RGBColor(0x0E,0x1B,0x3E),shape=MSO_SHAPE.RECTANGLE)
    rect(slide,0,0.92,SW,0.035,fill=CYAN,shape=MSO_SHAPE.RECTANGLE)
    rect(slide,0.45,0.18,0.62,0.56,fill=CYAN_DK,radius=0.25)
    txbox(slide,0.45,0.18,0.62,0.56,[str(num)],size=22,color=WHITE,bold=True,align=PP_ALIGN.CENTER,anchor=MSO_ANCHOR.MIDDLE)
    txbox(slide,1.25,0.10,11.0,0.5,[title],size=25,color=WHITE,bold=True)
    if subtitle: txbox(slide,1.25,0.56,11.7,0.32,[subtitle],size=11.5,color=MUTED)
    txbox(slide,12.35,7.14,0.8,0.3,[f"{num} / 5"],size=11,color=MUTED,align=PP_ALIGN.RIGHT)

def card(slide,x,y,w,h,title,fill=PANEL,title_color=CYAN,title_size=13,line=None):
    rect(slide,x,y,w,h,fill=fill,line=line)
    txbox(slide,x+0.14,y+0.08,w-0.28,0.3,[title],size=title_size,color=title_color,bold=True)

def chip(slide,x,y,w,h,text,fill=PANEL_LT,color=BODY,size=11,bold=False):
    r=rect(slide,x,y,w,h,fill=fill,line=CYAN_DK,line_w=0.75,radius=0.5)
    shape_text(r,[text],size=size,color=color,bold=bold); return r

def arrow(slide,x1,y1,x2,y2,color=CYAN,w=1.75):
    c=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x1),Inches(y1),Inches(x2),Inches(y2))
    c.line.color.rgb=color; c.line.width=Pt(w)
    le=c.line._get_or_add_ln(); e=le.makeelement(qn('a:tailEnd'),{'type':'triangle','w':'med','len':'med'})
    le.append(e); c.shadow.inherit=False; return c

def make_table(slide,x,y,w,h,data,col_widths=None,font_size=11,header_size=None,aligns=None):
    rows,cols=len(data),len(data[0])
    g=slide.shapes.add_table(rows,cols,Inches(x),Inches(y),Inches(w),Inches(h)); tbl=g.table
    tbl.first_row=False; tbl.horz_banding=False
    if col_widths:
        tot=sum(col_widths)
        for i,cw in enumerate(col_widths): tbl.columns[i].width=Emu(int(Inches(w)*cw/tot))
    for ri,row in enumerate(data):
        for ci,val in enumerate(row):
            cell=tbl.cell(ri,ci)
            cell.margin_left=cell.margin_right=Inches(0.06); cell.margin_top=cell.margin_bottom=Inches(0.02)
            cell.vertical_anchor=MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb=HEADROW if ri==0 else (ROWALT if ri%2==0 else PANEL)
            p=cell.text_frame.paragraphs[0]
            al=PP_ALIGN.CENTER if ri==0 else (aligns[ci] if aligns else PP_ALIGN.CENTER)
            _set_runs(p,val,(header_size or font_size) if ri==0 else font_size,
                      WHITE if ri==0 else BODY,bold=(ri==0),align=al)
            p.line_spacing=0.95
    return g

# ==================== SLIDE 1 ====================
s=add_slide()
header(s,1,"Introduction to Protection & Security",
 "Operating Systems  |  Protection = controlling access to resources  ·  Security = defending the system against threats")
card(s,0.45,1.12,6.05,1.02,"1.  Protection")
txbox(s,0.62,1.44,5.72,0.66,[[("Protection means ",0),("controlling how users and processes access system resources",1),
 (". It ensures that users and processes can access ",0),("only the resources and operations they are permitted to use",1),(".",0)]],size=11.5)
card(s,6.70,1.12,6.18,1.02,"2.  Security")
txbox(s,6.87,1.44,5.85,0.66,[[[("Security means ",0),("protecting the entire computer system",1),
 (" against unauthorized access, attacks, data theft, and damage.",0)]]],size=11.5)
txbox(s,0.45,2.26,8.0,0.3,["3.  Common Security Issues in Operating Systems"],size=13,color=CYAN,bold=True)
issues=[("Malware","Harmful software that can damage systems or steal information."),
 ("Unauthorized Access","Accessing a system or resource without permission."),
 ("Phishing","Fake emails or websites used to steal sensitive information."),
 ("Data Theft","Stealing confidential or personal information."),
 ("Denial of Service (DoS)","Overloading a system with requests to make its services unavailable.")]
iw,ih,gap=4.03,0.82,0.14
for (col,row),(name,desc) in zip([(0,0),(1,0),(2,0),(0,1),(1,1)],issues):
    x=0.45+col*(iw+gap); y=2.62+row*(ih+gap)
    rect(s,x,y,iw,ih,fill=PANEL); rect(s,x,y,0.055,ih,fill=CYAN,shape=MSO_SHAPE.RECTANGLE)
    txbox(s,x+0.16,y+0.08,iw-0.28,ih-0.14,[
        ([(name,True)],{"size":11.5,"color":WHITE,"space_after":1}),
        ([(desc,False)],{"size":10,"spacing":0.95})])
txbox(s,0.45,4.48,4.6,0.3,["4.  Protection & Security Mechanisms"],size=13,color=CYAN,bold=True)
txbox(s,5.35,4.50,7.5,0.3,["The following mechanisms will be explained in the next slides:"],size=11,color=MUTED)
mx=0.45
for name,w in zip(["Authentication","Authorization","Access Control","Encryption","Firewall","Antivirus","Auditing"],
                  [1.62,1.50,1.55,1.28,1.05,1.12,1.05]):
    chip(s,mx,4.86,w,0.40,name,size=10.5,bold=True,color=WHITE); mx+=w+0.12
txbox(s,0.45,5.42,6.5,0.28,["5.  The CIA Triad — Three Core Security Goals"],size=13,color=CYAN,bold=True)
def cia(x,y,w,h,t,d,c):
    r=rect(s,x,y,w,h,fill=PANEL_LT,line=CYAN_DK,line_w=1.0)
    shape_text(r,[([(t,True)],{"size":11.5,"color":c,"space_after":1}),([(d,False)],{"size":10,"spacing":0.95})],m=0.10)
cia(2.65,5.76,3.30,0.78,"Confidentiality","Only authorized people can access information.",CYAN)
cia(0.50,6.64,3.30,0.74,"Integrity","Data should not be modified without authorization.",GREEN)
cia(4.80,6.64,3.30,0.74,"Availability","Resources should be available whenever needed.",AMBER)
arrow(s,3.55,6.54,2.60,6.64,color=MUTED,w=1.2); arrow(s,5.05,6.54,5.95,6.64,color=MUTED,w=1.2)
arrow(s,3.80,7.00,4.80,7.00,color=MUTED,w=1.2)
rect(s,8.65,5.42,4.23,1.96,fill=PANEL,line=CYAN_DK,line_w=1.0)
txbox(s,8.81,5.52,3.95,0.3,["Key Distinction"],size=13,color=CYAN,bold=True)
txbox(s,8.81,5.90,3.95,1.42,[
 ([("•  Protection ",True),("— controls access to resources.",False)],{"size":11.5,"space_after":7}),
 ([("•  Security ",True),("— protects the overall system against threats.",False)],{"size":11.5})],spacing=1.05)

# ==================== SLIDE 2 ====================
s=add_slide()
header(s,2,"Protection Domains and Access Matrix",
 "A protection domain defines a user's access rights  ·  The Access Matrix is the OS mechanism that records them")
txbox(s,0.45,1.08,5.9,0.3,["1.  Protection Domains"],size=13,color=CYAN,bold=True)
txbox(s,0.45,1.40,5.95,0.95,[
 ([("Definition: ",True),("A protection domain defines ",False),("what resources a user or process can access",True),
  (" and ",False),("what operations it can perform",True),(".",False)],{"space_after":4}),
 ([("Domain = Set of Access Rights.  ",True),("A domain specifies which resources can be accessed and which operations are allowed — ",False),
  ("Read, Write, Execute, Delete.",True)],{})],size=11,spacing=1.02)
txbox(s,0.45,2.48,5.9,0.3,["Example: College Computer System"],size=12,color=WHITE,bold=True)
make_table(s,0.45,2.80,5.95,1.75,[
 ["Resource","Student","Admin"],
 ["View Notes","Yes","Yes"],["Edit Notes","No","Yes"],
 ["Delete Student Records","No","Yes"],["View Results","Yes","Yes"]],
 col_widths=[2.6,1.2,1.2],font_size=11)
txbox(s,0.45,4.70,5.95,0.6,[
 [("Different users have ",False),("different protection domains",True),
  (" depending on their access rights — the table above shows two domains: Student and Admin.",False)]],size=11)
rect(s,0.45,5.45,5.95,1.5,fill=PANEL,line=CYAN_DK,line_w=1.0)
txbox(s,0.61,5.55,5.65,1.35,[
 ([("Domain = Set of Access Rights",True)],{"size":12,"color":CYAN,"space_after":4}),
 ([("•  Resources: notes, records, results",False)],{"size":11,"space_after":2}),
 ([("•  Operations: Read, Write, Execute, Delete",False)],{"size":11})])
txbox(s,6.70,1.08,6.2,0.3,["2.  Access Matrix"],size=13,color=CYAN,bold=True)
txbox(s,6.70,1.40,6.2,0.95,[
 ([("Definition: ",True),("An Access Matrix is a security mechanism used by an operating system to define ",False),
  ("which user or process can perform which operations on which resources",True),(".",False)],{"space_after":4}),
 ([("In simple words, it is a table of permissions.",False)],{})],size=11,spacing=1.02)
txbox(s,6.70,2.48,6.2,0.3,["Example Access Matrix"],size=12,color=WHITE,bold=True)
make_table(s,6.70,2.80,6.2,1.25,[
 ["User / Resource","File A","File B"],
 ["Student","Read","Read, Write"],
 ["Admin","Read, Write","Read, Write, Delete"]],col_widths=[2.0,1.6,2.2],font_size=11)
txbox(s,6.70,4.22,6.2,1.05,[
 ([("•  Rows: ",True),("Subjects or protection domains (users / processes).",False)],{"space_after":3}),
 ([("•  Columns: ",True),("Objects or resources (files, memory, devices).",False)],{"space_after":3}),
 ([("•  Cells: ",True),("Access rights (Read, Write, Execute, Delete).",False)],{})],size=11)
ch_y=5.55
chip(s,6.70,ch_y,1.85,0.5,[[("Subject = WHO",True)]],size=11,color=CYAN)
chip(s,8.75,ch_y,2.45,0.5,[[("Access Rights = WHAT ACTION",True)]],size=11,color=GREEN)
chip(s,11.40,ch_y,1.50,0.5,[[("Object = WHAT",True)]],size=11,color=AMBER)
arrow(s,8.55,ch_y+0.25,8.75,ch_y+0.25,color=MUTED,w=1.4)
arrow(s,11.20,ch_y+0.25,11.40,ch_y+0.25,color=MUTED,w=1.4)
txbox(s,6.70,6.25,6.2,0.75,[
 [("Each cell of the matrix answers one question: ",False),("WHO",True),(" can do ",False),
  ("WHAT ACTION",True),(" on ",False),("WHAT RESOURCE",True),(".",False)]],size=11)

# ==================== SLIDE 3 ====================
s=add_slide()
header(s,3,"Access Control List (ACL) and Capability List",
 "Both implement the same Access Matrix — they organize permissions from different perspectives")
txbox(s,0.45,1.06,12.4,0.3,[[("ACL and Capability List are two implementations of the Access Matrix, but they organize permissions differently.",False)]],size=11.5)
card(s,0.45,1.44,6.05,3.35,"1.  Access Control List (ACL)")
txbox(s,0.62,1.78,5.72,0.62,[
 ([("Definition: ",True),("ACL stores permissions with each object.",True),
  (" Each object (e.g., File A, File B) maintains its own list of users and their permissions.",False)],{})],size=11)
txbox(s,0.62,2.46,5.72,0.28,["Example: File A ACL"],size=11.5,color=WHITE,bold=True)
make_table(s,0.62,2.76,5.70,1.30,[
 ["User","Permission"],["Student","Read"],["Teacher","Read, Write"],["Admin","Read, Write, Delete"]],
 col_widths=[1.6,2.6],font_size=11)
rect(s,0.62,4.18,5.70,0.46,fill=PANEL_LT,line=CYAN_DK)
txbox(s,0.74,4.24,5.5,0.34,[[("File → Who can access me?",True)]],size=12,color=CYAN,anchor=MSO_ANCHOR.MIDDLE)
fb=rect(s,0.62,4.78,1.55,0.55,fill=PANEL,line=CYAN_DK)
shape_text(fb,[[("File A",True)]],size=11,color=WHITE)
for i,u in enumerate(["Student","Teacher","Admin"]):
    ub=rect(s,3.05,4.72+i*0.36,1.45,0.32,fill=ROWALT,line=CYAN_DK)
    shape_text(ub,[[(u,False)]],size=9.5)
    arrow(s,2.17,5.05+ (1-i)*0.0, 3.05, 4.88+i*0.36,color=MUTED,w=1.1)
card(s,6.70,1.44,6.18,3.35,"2.  Capability List")
txbox(s,6.87,1.78,5.85,0.62,[
 ([("Definition: ",True),("Capability List stores the objects and permissions available to each user or process.",True)],{})],size=11)
txbox(s,6.87,2.46,5.85,0.28,["Example Capability List"],size=11.5,color=WHITE,bold=True)
make_table(s,6.87,2.76,5.83,1.30,[
 ["User","Object","Permission"],
 ["Student","File A","Read"],["Student","File B","Write"],["Teacher","File A","Read, Write"]],
 col_widths=[1.5,1.3,2.0],font_size=11)
rect(s,6.87,4.18,5.83,0.46,fill=PANEL_LT,line=CYAN_DK)
txbox(s,6.99,4.24,5.6,0.34,[[("User → What can I access?",True)]],size=12,color=CYAN,anchor=MSO_ANCHOR.MIDDLE)
ub=rect(s,6.87,4.78,1.55,0.55,fill=PANEL,line=CYAN_DK)
shape_text(ub,[[("Student",True)]],size=11,color=WHITE)
for i,f in enumerate(["File A","File B"]):
    fb2=rect(s,9.30,4.72+i*0.36,1.45,0.32,fill=ROWALT,line=CYAN_DK)
    shape_text(fb2,[[(f,False)]],size=9.5)
    arrow(s,8.42,5.05,9.30,4.88+i*0.36,color=MUTED,w=1.1)
txbox(s,0.45,4.95,12.4,0.28,["3.  ACL vs Capability List"],size=13,color=CYAN,bold=True)
make_table(s,0.45,5.28,12.43,1.35,[
 ["Access Control List (ACL)","Capability List"],
 ["Object-based","Subject-based"],
 ["Associated with objects","Associated with subjects"],
 ["Shows who can access an object","Shows what a subject can access"],
 ["File → Users → Permissions","User → Objects → Permissions"]],
 col_widths=[1,1],font_size=11)
txbox(s,0.45,6.75,12.4,0.55,[
 [("Important: ",True),("Every object can have a different ACL, and each user/process maintains its own capability list. ",False),
  ("Both represent the same Access Matrix from different perspectives.",True)]],size=11.5)

# ==================== SLIDE 4 ====================
s=add_slide()
header(s,4,"Security Mechanisms and Privilege Levels",
 "Authentication vs Authorization  ·  Encryption  ·  Firewall / Antivirus / Auditing  ·  User Mode vs Kernel Mode")
card(s,0.45,1.06,6.05,1.28,"1.  Authentication vs Authorization")
txbox(s,0.62,1.40,5.72,0.88,[
 ([("Authentication: ",True),("verifies the identity of a user — ",False),("WHO ARE YOU?",True)],{"space_after":3}),
 ([("Authorization: ",True),("determines what resources and operations a user may access — ",False),("WHAT ARE YOU ALLOWED TO DO?",True)],{})],size=10.5,spacing=1.0)
rect(s,0.45,2.44,6.05,0.62,fill=PANEL_LT,line=CYAN_DK)
txbox(s,0.61,2.50,5.75,0.5,[
 [("College portal example: ",True),("correct password = Authentication; viewing marks but not modifying them = Authorization.",False)]],
 size=10.5,anchor=MSO_ANCHOR.MIDDLE)
card(s,6.70,1.06,6.18,2.00,"2.  Encryption")
txbox(s,6.87,1.40,5.85,0.6,[
 [("Definition: ",True),("Encryption converts readable data (",False),("Plaintext",True),(") into an unreadable format (",False),
  ("Ciphertext",True),(") using an encryption algorithm and a key.",False)]],size=10.5)
labels=[("Plaintext",0),("Encryption + Key",1),("Ciphertext",2),("Decryption + Key",3),("Plaintext",4)]
bw=[1.15,1.55,1.15,1.55,1.05]; bx=6.80
boxes=[]
for (t,_),w in zip(labels,bw):
    b=rect(s,bx,2.12,w,0.42,fill=ROWALT,line=CYAN_DK)
    shape_text(b,[[(t,False)]],size=9); boxes.append((bx,w)); bx+=w+0.18
for i in range(4):
    arrow(s,boxes[i][0]+boxes[i][1],2.33,boxes[i+1][0],2.33,color=CYAN,w=1.5)
txbox(s,6.87,2.66,5.85,0.36,[
 [("Symmetric",True),(": same key to encrypt/decrypt — e.g. ",False),("AES",True),("   |   ",False),
  ("Asymmetric",True),(": Public Key + Private Key pair — e.g. ",False),("RSA",True)]],size=10.5)
defs=[("3.  Firewall","Monitors and controls incoming and outgoing network traffic based on predefined security rules."),
      ("4.  Antivirus","Software that detects, prevents, and removes malicious software (malware)."),
      ("5.  Auditing","Recording and monitoring system activities to identify suspicious or unauthorized actions."),
      ("6.  Domain Switching","Changing a process's protection domain so it operates with different resources and permissions.")]
cw=(12.43-3*0.14)/4
for i,(t,d) in enumerate(defs):
    x=0.45+i*(cw+0.14)
    rect(s,x,3.20,cw,1.28,fill=PANEL)
    txbox(s,x+0.12,3.28,cw-0.24,0.28,[t],size=11.5,color=CYAN,bold=True)
    txbox(s,x+0.12,3.58,cw-0.24,0.85,[[(d,False)]],size=9.5,spacing=0.95)
rect(s,0.45,4.56,12.43,0.42,fill=PANEL_LT,line=CYAN_DK)
txbox(s,0.61,4.60,12.1,0.34,[
 [("Domain switching example: ",True),("a normal user requests an administrator-level operation; the OS checks authorization before allowing it.",False)]],
 size=10.5,anchor=MSO_ANCHOR.MIDDLE)
txbox(s,0.45,5.14,12.4,0.28,["7.  Privilege Levels — two execution modes"],size=13,color=CYAN,bold=True)
rect(s,0.45,5.50,3.60,1.30,fill=PANEL,line=CYAN_DK)
txbox(s,0.61,5.58,3.3,1.15,[
 ([("User Mode",True)],{"size":12,"color":CYAN,"space_after":3}),
 ([("•  Runs normal applications (Chrome, Calculator, Notepad)",False)],{"size":9.5,"space_after":2}),
 ([("•  Limited access to hardware; no privileged operations",False)],{"size":9.5})])
rect(s,4.25,5.50,4.30,1.30,fill=PANEL,line=CYAN_DK)
flow=[("User Application",0.95),("System Call",0.85),("OS Kernel",0.80),("Hardware",0.70)]
fx=4.42
for t,w in flow:
    b=rect(s,fx,5.92,w,0.5,fill=ROWALT,line=CYAN_DK); shape_text(b,[[(t,False)]],size=8.5)
    if t!="Hardware": arrow(s,fx+w,6.17,fx+w+0.15,6.17,color=CYAN,w=1.4)
    fx+=w+0.15
txbox(s,4.42,5.56,4.0,0.3,["Switching between modes"],size=10.5,color=MUTED,bold=True)
rect(s,8.75,5.50,4.13,1.30,fill=PANEL,line=CYAN_DK)
txbox(s,8.91,5.58,3.85,1.15,[
 ([("Kernel Mode",True)],{"size":12,"color":GREEN,"space_after":3}),
 ([("•  Runs the operating system kernel",False)],{"size":9.5,"space_after":2}),
 ([("•  Privileged access to hardware and system resources; can execute privileged instructions",False)],{"size":9.5})])
txbox(s,0.45,6.92,12.4,0.35,[
 [("Privilege levels determine what operations a program or user is allowed to perform in an operating system.",False)]],size=10.5,color=MUTED)

# ==================== SLIDE 5 ====================
s=add_slide()
header(s,5,"Security Attacks, Threats and Security Models",
 "Common attacks  ·  Threat vs Attack  ·  Bell-LaPadula, Biba and Clark-Wilson models")
txbox(s,0.45,1.06,6.0,0.3,["1.  Security Attacks and Threats"],size=13,color=CYAN,bold=True)
make_table(s,0.45,1.42,6.0,2.85,[
 ["Attack","Main Characteristic"],
 ["Virus","Attaches to other files or programs and spreads when they run."],
 ["Worm","Self-replicates and spreads automatically."],
 ["Trojan Horse","Disguised as legitimate software."],
 ["Ransomware","Encrypts or locks data and demands payment."],
 ["DoS","Makes services unavailable by overwhelming them with requests."],
 ["Spoofing","Pretends to be a trusted user, device, or system."]],
 col_widths=[1.3,4.2],font_size=10,aligns=[PP_ALIGN.CENTER,PP_ALIGN.LEFT])
txbox(s,0.45,4.45,6.0,0.85,[
 [("A ",False),("threat",True),(" is a potential danger to a system, while an ",False),
  ("attack",True),(" is an actual attempt to exploit a weakness.",False)]],size=11.5)
txbox(s,0.45,5.42,6.0,0.3,["Comparison Summary"],size=12,color=WHITE,bold=True)
make_table(s,0.45,5.74,6.0,1.15,[
 ["Security Model","Main Focus"],
 ["Bell-LaPadula","Confidentiality"],
 ["Biba","Integrity"],
 ["Clark-Wilson","Integrity through controlled transactions"]],
 col_widths=[1.9,3.6],font_size=10.5,aligns=[PP_ALIGN.LEFT,PP_ALIGN.LEFT])
txbox(s,6.75,1.06,6.13,0.3,["2.  Security Models"],size=13,color=CYAN,bold=True)
txbox(s,6.75,1.38,6.13,0.55,[
 [("Definition: ",True),("A security model defines rules and policies that determine how information and resources should be accessed.",False)]],
 size=11)
def model_card(y,h,title,color,lines):
    rect(s,6.75,y,6.13,h,fill=PANEL,line=CYAN_DK,line_w=0.75)
    txbox(s,6.91,y+0.07,5.85,0.28,[title],size=11.5,color=color,bold=True)
    txbox(s,6.91,y+0.37,5.85,h-0.44,[([(t,b)] if isinstance(t,str) else t) for t,b in lines],size=10,spacing=0.95)
model_card(2.02,1.62,"Bell-LaPadula Model — Confidentiality",CYAN,[
 ("Focuses on Confidentiality: protects sensitive information from unauthorized reading.",False),
 ("•  No Read Up: a user cannot read information at a higher security level.",False),
 ("•  No Write Down: a user cannot write information to a lower security level.",False),
 ("•  Example: a low-security user cannot read highly classified documents.",False)])
model_card(3.74,1.44,"Biba Model — Integrity",GREEN,[
 ("Focuses on Integrity: protects information from unauthorized or improper modification.",False),
 ("•  No Read Down: a user cannot read information at a lower integrity level.",False),
 ("•  No Write Up: a user cannot modify information at a higher integrity level.",False)])
model_card(5.28,1.44,"Clark-Wilson Model — Integrity via Controlled Transactions",AMBER,[
 ("Maintains data integrity through controlled operations.",False),
 ("•  Only authorized and validated operations can modify important data.",False),
 ("•  Example: banking transactions must follow approved procedures.",False)])
rect(s,0.45,6.60,12.43,0.62,fill=RGBColor(0x0E,0x1B,0x3E),line=CYAN_DK,line_w=1.0)
txbox(s,0.65,6.66,12.05,0.5,[
 [("Conclusion: ",True),("Protection and Security mechanisms are essential components of an Operating System. They ensure that system resources are accessed only by authorized users, information remains confidential and accurate, and system services remain available.",False)]],
 size=11,anchor=MSO_ANCHOR.MIDDLE)

prs.save("/mnt/agents/output/Protection_Security_OS.pptx")
print("Saved 5 slides OK")