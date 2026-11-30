import re, pathlib
p=pathlib.Path('/home/msdn/gamezipper-tools/llms.txt')
t=p.read_text()
# collapse blank line between two list entries (prev line starts "- ", next line starts "- ")
out=[]
lines=t.split('\n')
i=0
fixed=0
while i < len(lines):
    out.append(lines[i])
    if (lines[i].startswith('- ') and i+2 < len(lines)
        and lines[i+1]=='' and lines[i+2].startswith('- ')):
        i+=2; fixed+=1
        continue
    i+=1
p.write_text('\n'.join(out))
print('collapsed:', fixed)
