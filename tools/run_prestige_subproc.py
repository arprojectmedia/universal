import subprocess, sys, os
venv_py = os.path.join(os.getcwd(), '.venv', 'Scripts', 'python.exe')
proc = subprocess.Popen([venv_py, 'run_quality_pass2.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
out, _ = proc.communicate('2\nLacLeman\n')
print(out)
