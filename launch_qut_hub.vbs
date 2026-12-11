Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\jesus\Downloads\uci_practice_app\uci_app"
WshShell.Run "pythonw app.py", 0, False
WshShell.Run "msedge --app=http://127.0.0.1:5000", 1, False