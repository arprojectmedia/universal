' ═══════════════════════════════════════════════════════════════════════════
'   ARRÊT SERVEUR - DASHBOARD ADMIN UNIVERSAL PRO
'   Arrête proprement le serveur FastAPI en arrière-plan
' ═══════════════════════════════════════════════════════════════════════════

Set objShell = CreateObject("WScript.Shell")
Set objWMIService = GetObject("winmgmts:\\.\root\cimv2")

' Chercher les processus python.exe qui exécutent admin_server.py ou start_admin.py
strQuery = "SELECT * FROM Win32_Process WHERE Name = 'python.exe'"
Set colProcesses = objWMIService.ExecQuery(strQuery)

intKilledCount = 0
strKilledPIDs = ""

For Each objProcess In colProcesses
    ' Vérifier si la ligne de commande contient "admin_server" ou "start_admin"
    strCommandLine = objProcess.CommandLine
    If Not IsNull(strCommandLine) Then
        If InStr(LCase(strCommandLine), "admin_server.py") > 0 Or _
           InStr(LCase(strCommandLine), "start_admin.py") > 0 Then
            ' Tuer le processus
            objProcess.Terminate()
            intKilledCount = intKilledCount + 1
            strKilledPIDs = strKilledPIDs & objProcess.ProcessId & ", "
        End If
    End If
Next

' Afficher résultat
If intKilledCount > 0 Then
    strKilledPIDs = Left(strKilledPIDs, Len(strKilledPIDs) - 2) ' Enlever dernière virgule
    MsgBox "Serveur Universal Pro arrêté avec succès !" & vbCrLf & vbCrLf & _
           "Processus arrêtés : " & intKilledCount & vbCrLf & _
           "PID : " & strKilledPIDs, _
           vbInformation, "Universal Pro - Arrêt Serveur"
Else
    MsgBox "Aucun serveur Universal Pro en cours d'exécution." & vbCrLf & vbCrLf & _
           "Le serveur est peut-être déjà arrêté.", _
           vbInformation, "Universal Pro - Arrêt Serveur"
End If

WScript.Quit 0
