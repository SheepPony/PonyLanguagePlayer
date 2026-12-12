import time
import subprocess
import os
import os.path
import random

outpath="./DL-GERMAN-DUB"

targets='''
S1E01 https://www.youtube.com/watch?v=qGbHZjFpzDo
S1E02 https://www.youtube.com/watch?v=Z3CJbPAEE9s
S1E03 https://www.youtube.com/watch?v=qpNnk09Ik9U
S1E04 https://www.youtube.com/watch?v=cGI4tGbIdFw
S1E05 https://www.youtube.com/watch?v=o8xhhAodDi8
S1E06 https://www.youtube.com/watch?v=rR4mV19bhsI
S1E07 https://www.youtube.com/watch?v=P_9u6j36wYw
'''

targets=targets.split("\n")
targets=[i.strip() for i in targets]
targets=[i for i in targets if i]

existing=os.listdir(outpath)

for target in targets:
	ep,url = target.split(" ")
	print(ep)
	exists=False
	for e in existing:
		if e.startswith(ep):
			exists=True
			break
	if exists:
		continue
	
	print("Call yt-dlp")
	subprocess.run([
		"yt-dlp-master",
		"--cookies=/home/chan/Downloads/cookies.firefox-private-YT.txt",
		"-o",outpath+F"/{ep}_%(id)s.%(ext)s",
		url],check=True)
	
	print("Sleep")
	time.sleep(300+random.random()*600)
