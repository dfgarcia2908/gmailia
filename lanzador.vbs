Set WinScriptHost = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

baseDir = "C:\gmailia"
pythonExe = ""

If fso.FileExists(baseDir & "\.venv\Scripts\python.exe") Then
    pythonExe = baseDir & "\.venv\Scripts\python.exe"
ElseIf fso.FileExists(baseDir & "\venv\Scripts\python.exe") Then
    pythonExe = baseDir & "\venv\Scripts\python.exe"
Else
    On Error Resume Next
    pythonExe = WinScriptHost.RegRead("HKLM\SOFTWARE\Python\PythonCore\3.14\InstallPath") & "python.exe"
    If Err.Number <> 0 Or Not fso.FileExists(pythonExe) Then
        Err.Clear
        pythonExe = WinScriptHost.RegRead("HKLM\SOFTWARE\Python\PythonCore\3.13\InstallPath") & "python.exe"
    End If
    If Err.Number <> 0 Or Not fso.FileExists(pythonExe) Then
        Err.Clear
        pythonExe = WinScriptHost.RegRead("HKLM\SOFTWARE\Python\PythonCore\3.12\InstallPath") & "python.exe"
    End If
    On Error GoTo 0
End If

If pythonExe = "" Or Not fso.FileExists(pythonExe) Then
    pythonExe = "py.exe"
    cmd = "cmd /c cd /d " & Chr(34) & baseDir & Chr(34) & " && py -3 gmailia.py"
Else
    cmd = Chr(34) & pythonExe & Chr(34) & " " & Chr(34) & baseDir & "\gmailia.py" & Chr(34)
End If

WinScriptHost.CurrentDirectory = baseDir
WinScriptHost.Run cmd, 0, False

Set fso = Nothing
Set WinScriptHost = Nothing
