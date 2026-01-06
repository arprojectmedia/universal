' ═══════════════════════════════════════════════════════════════════════════
'   LANCEUR SILENCIEUX - UNIVERSAL PRO ADMIN DASHBOARD
'   Option A (Local-First, Zéro Coût)
' ═══════════════════════════════════════════════════════════════════════════

Option Explicit

Dim fso, file, folder, batPath, shell

Set fso = CreateObject("Scripting.FileSystemObject")
Set file = fso.GetFile(WScript.ScriptFullName)
folder = file.ParentFolder

batPath = """" & folder & "\START_ADMIN_DASHBOARD.bat" & """"

Set shell = CreateObject("WScript.Shell")
' 0 = fenêtre cachée, False = ne pas attendre la fin
shell.Run batPath, 0, False

Set shell = Nothing
Set file = Nothing
Set fso = Nothing

' ═══════════════════════════════════════════════════════════════════════════
