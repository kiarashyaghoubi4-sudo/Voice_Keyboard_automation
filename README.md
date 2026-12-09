[فارسی](README.fa.md)

# Voice Keyboard Automation Assistant

this project is a keyboard Automator assistant that can do a lot of keyboards commands.
it can press button to trigger different commands in apps or ask to type something in an entry.
it can also trigger different hotkeys on system or apps.
it is very useful for automating tasks.

**how it works:**
wake word detection -> command listening -> STT -> AI command parser -> execution -> loop

**modules:**
- wake work -> openwakeword -> special wake word
- listener -> Vosk + persian&english model
- parser  -> AI api
- executor -> pyautogui
- gui -> cutom tkinter
----------
## Quick start

clone the repo from github:
```powershell
git clone https://github.com/kiarashyaghoubi4-sudo/Voice_Keyboard_automation
cd Voice_Keyboard_automation
```

create venv:
```powershell
py -m venv .venv
```

activate venv(powershell):
```powershell
./.venv/scripts/activate.ps1
```

cmd:
```cmd
./.venv/scripts/activate
```

run the program:
```powershell
python main.py
```
------
