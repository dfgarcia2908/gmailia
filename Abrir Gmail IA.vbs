Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

baseDir = fso.GetParentFolderName(WScript.ScriptFullName)
bat = baseDir & "\Abrir Gmail IA.bat"

If Not fso.FileExists(bat) Then
    MsgBox "No se encuentra Abrir Gmail IA.bat en " & baseDir, vbCritical, "Gmail IA"
    WScript.Quit 1
End If

shell.CurrentDirectory = baseDir
shell.Run """" & bat & """", 1, False

Set fso = Nothing
Set shell = Nothing
