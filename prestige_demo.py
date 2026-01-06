"""
Petit runner de démonstration : crée des tuiles d'exemple puis lance run_quality_pass2.py en mode Prestige
"""
import subprocess, sys, os

# Create example tiles
subprocess.check_call([sys.executable, os.path.join('tools', 'create_prestige_example.py')])

# Run the prestige mode by providing inputs: choose option 2 then provide 'LacLeman' as zone
p = subprocess.Popen(['py', '-3', 'run_quality_pass2.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
# feed '2' then the area name
out, _ = p.communicate('2\nLacLeman\n')
print(out)
