"""Generate KLART themes from the colour tokens in the desktop."""
from pathlib import Path
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'store/themes'
PAL = json.loads((OUT/'palett.json').read_text())
EXT = OUT/'klart-editor'
EXT.mkdir(exist_ok=True)
def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')

def editor(c, dark):
    groups = {
        'paper': 'editor.background editorGutter.background tab.activeBackground input.background dropdown.background editorWidget.background quickInput.background terminal.background',
        'panel': 'sideBar.background activityBar.background editor.lineHighlightBackground titleBar.activeBackground titleBar.inactiveBackground panel.background editorHoverWidget.background breadcrumb.background',
        'ink': 'foreground editor.foreground sideBar.foreground tab.activeForeground titleBar.activeForeground input.foreground menu.foreground list.activeSelectionForeground terminal.foreground',
        'tabs': 'editorGroupHeader.tabsBackground tab.inactiveBackground menu.background',
        'muted': 'editorLineNumber.foreground editorWhitespace.foreground activityBar.inactiveForeground tab.inactiveForeground descriptionForeground',
        'line': 'sideBar.border panel.border tab.border input.border editorGroup.border titleBar.border activityBar.border editorIndentGuide.background1',
        'sel': 'editor.selectionBackground list.activeSelectionBackground list.hoverBackground list.inactiveSelectionBackground quickInputList.focusBackground',
        'accent': 'editorCursor.foreground editorLineNumber.activeForeground focusBorder tab.activeBorderTop activityBar.foreground activityBar.activeBorder progressBar.background textLink.foreground button.background badge.background',
        'mark': 'button.hoverBackground list.highlightForeground',
    }
    colors = {k:c[t] for t,keys in groups.items() for k in keys.split()}
    colors.update({'statusBar.background':'#304e58','statusBar.noFolderBackground':'#304e58',
        'statusBar.foreground':'#ffffff','button.foreground':c['paper'],'badge.foreground':c['paper'],
        'quickInputList.focusForeground':c['ink'],'editor.findMatchBackground':c['warn']+'55',
        'editor.inactiveSelectionBackground':c['sel']+'88','editor.selectionHighlightBackground':c['mark']+'33'})
    scopes = [
        ('comment, punctuation.definition.comment',c['muted'],'italic'),
        ('keyword, storage, keyword.control','#c6a3c0' if dark else '#774670',''),
        ('string, string.quoted, markup.inline.raw','#b8d0a2' if dark else '#3d6638',''),
        ('constant, constant.numeric, constant.language','#ebcb8b' if dark else '#8d4a20',''),
        ('entity.name.function, support.function, meta.function-call','#97c5d1' if dark else '#1a536c',''),
        ('entity.name.type, support.type, entity.name.class, markup.heading',c['accent'],'bold'),
        ('variable, variable.parameter',c['ink'],''),
        ('invalid, markup.deleted','#f0a690' if dark else '#a53923','')]
    return dict(name='KLART '+('Natt' if dark else 'Dag'),type='dark' if dark else 'light',
                colors=colors,tokenColors=[dict(scope=s.split(', '),settings=dict(foreground=f,fontStyle=t)) for s,f,t in scopes])

themes=[]
for mode,c in PAL.items():
    dark=mode=='dark'
    ed=editor(c,dark)
    write(EXT/(mode+'.json'),ed)
    themes.append(dict(label=ed['name'],uiTheme='vs-dark' if dark else 'vs',path='./'+mode+'.json'))
    dest=OUT/mode
    dest.mkdir(exist_ok=True)
    (dest/'zathurarc').write_text(('''set font "Inter 11"
set default-bg "{paper}"
set default-fg "{ink}"
set statusbar-bg "{panel}"
set statusbar-fg "{muted}"
set inputbar-bg "{tabs}"
set inputbar-fg "{ink}"
set completion-bg "{panel}"
set completion-fg "{ink}"
set completion-highlight-bg "{sel}"
set completion-highlight-fg "{ink}"
set highlight-color "{mark}"
set highlight-active-color "{warn}"
set recolor-lightcolor "{paper}"
set recolor-darkcolor "{ink}"
set recolor false
''').format(**c))
    (dest/'keepassxc.qss').write_text(('''QWidget {{ color:{ink}; background:{paper}; font-family:Inter; font-size:10pt; }}
QMenuBar, QToolBar, QStatusBar, QHeaderView::section {{background:{panel}; padding:5px; border:0;}}
QAbstractItemView, QLineEdit, QComboBox, QTextEdit {{border:1px solid {line}; selection-background-color:{sel}; selection-color:{ink}; padding:4px;}}
QPushButton, QTabBar::tab {{background:{tabs};color:{ink};border:1px solid {line};padding:6px 12px;}}
QPushButton:hover, QTabBar::tab:selected, QMenu::item:selected {{background:{sel};color:{accent};}}
QPushButton:focus,QLineEdit:focus {{border:1px solid {accent};}}
QWidget:disabled {{color:{dim};}}
''').format(**c))
    (dest/'gtk.css').write_text(('''@define-color window_bg_color {paper};
@define-color window_fg_color {ink};
@define-color view_bg_color {paper};
@define-color view_fg_color {ink};
@define-color headerbar_bg_color {panel};
@define-color headerbar_fg_color {ink};
@define-color accent_bg_color {accent};
@define-color accent_fg_color {paper};
@define-color accent_color {mark};
@define-color card_bg_color {panel};
window {{font-family: Inter, sans-serif;}}
''').format(**c))
    mail={'manifest_version':2,'name':ed['name']+' · Thunderbird','version':'1.0',
          'browser_specific_settings':{'gecko':{'id':f'klart-{mode}@themes.invalid'}},
          'theme':{'colors':dict(frame=c['tabs'],tab_background_text=c['muted'],tab_selected=c['paper'],
                tab_text=c['ink'],toolbar=c['panel'],toolbar_text=c['ink'],toolbar_field=c['paper'],
                toolbar_field_text=c['ink'],popup=c['paper'],popup_text=c['ink'],sidebar=c['panel'],
                sidebar_text=c['ink'],icons=c['accent'],tab_line=c['mark'],highlight=c['sel'],highlight_text=c['ink'])}}
    write(dest/'thunderbird.json',mail)
    with zipfile.ZipFile(OUT/('KLART-'+mode+'.xpi'),'w',zipfile.ZIP_DEFLATED) as z:
        z.write(dest/'thunderbird.json','manifest.json')
write(EXT/'package.json',dict(name='klart-editor',displayName='KLART Dag och Natt',
    description='Två färgteman för KLART OS',version='0.1.0',publisher='klart',
    engines={'vscode':'^1.85.0'},categories=['Themes'],contributes={'themes':themes}))
xml="""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
<Metadata><Identity Language="en-US" Id="klart-editor" Version="0.1.0" Publisher="klart"/>
<DisplayName>KLART Dag och Natt</DisplayName><Description xml:space="preserve">Färger för KLART OS</Description>
<Categories>Themes</Categories><Properties>
<Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.85.0"/>
<Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value="ui"/>
</Properties></Metadata><Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
<Dependencies/><Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets></PackageManifest>"""
with zipfile.ZipFile(OUT/'KLART-Editor.vsix','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('extension.vsixmanifest',xml)
    z.writestr('[Content_Types].xml','''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="json" ContentType="application/json"/><Default Extension="vsixmanifest" ContentType="text/xml"/></Types>''')
    for f in sorted(EXT.glob('*.json')):
        z.write(f,'extension/'+f.name)
