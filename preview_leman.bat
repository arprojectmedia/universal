@echo off
REM Preview 5s sur le Léman - Windows PowerShell

C:\Users\alexa\PyCharmMiscProject\.venv\Scripts\python.exe -c ^
"from universal.Prestige.DroneLikeVision.DroneLikeCore import DroneLikePREMIUM; ^
import json; ^
plan = json.load(open('universal/Prestige/DroneLikeVision/presets/example_lac_leman.json')); ^
dlv = DroneLikePREMIUM(); ^
print('Preview:', dlv.run_plan({**plan, 'duration':5, 'quality':'preview'}))"
