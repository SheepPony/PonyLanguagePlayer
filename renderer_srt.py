import sys
import json
import html
import threading
import http.server
import math
import subprocess
import os
import os.path
import random

import renderer_common

srtf = sys.argv[1]
print("Read SRT file at",srtf)
assert srtf.endswith(".srt")
with open(srtf,"r",encoding="utf-8") as f:
	sdat = f.read()
def parse_srt_time(s):
	s=s.strip()
	t,ms = s.split(",")
	hr,mn,sc = t.split(":")
	return int(hr)*3600+int(mn)*60+int(sc)+int(ms)/1000
grouped_raw=[{}]
for line in sdat.split("\n"):
	line=line.strip()
	print(repr(line))
	if line=="":
		grouped_raw.append({})
	elif "index" not in grouped_raw[-1]:
		grouped_raw[-1]["index"]=int(line)
	elif "start" not in grouped_raw[-1]:
		st,et = line.split("-->")
		st=parse_srt_time(st)
		et=parse_srt_time(et)
		grouped_raw[-1]["start"]=st
		grouped_raw[-1]["end"]=et
	else:
		if "texts" not in grouped_raw[-1]:
			grouped_raw[-1]["texts"]=[]
		grouped_raw[-1]["texts"].append(line)
		
grouped_lines=[]
for i in grouped_raw:
	if "index" not in i:
		continue
	if "start" not in i:
		continue
	if "texts" not in i:
		continue
	grouped_lines.append(i)
	
print("  SRT parsed!")

vpath = sys.argv[2]
print("Read video at",vpath)

outpath = sys.argv[3]
outname=os.path.split(outpath)[-1]
print("Output file at",outpath+".*")

no_encode = "--no-encode" in sys.argv
print("No-Encode",no_encode)

print("Build page...")
vidtype = "mp4" if no_encode else "webm"
doc_encoded = renderer_common.generate_doc(
	grouped_lines,
	video_path=outname+"."+vidtype,
	video_mimetype="video/"+vidtype)
print("  Built!")


print("Write HTML...")
with open(outpath+".html","wb") as f:
	f.write(doc_encoded)
print("Encode Video...")
if no_encode:
	subprocess.run(
		["ffmpeg",
		"-hide_banner", "-loglevel", "error","-stats",
		"-i",vpath,
		"-c:v","copy",
		"-c:a","copy",
		"-f","mp4",
		"-y",outpath+".mp4"],check=True)
else:
	subprocess.run(
		["ffmpeg",
		"-hide_banner", "-loglevel", "error","-stats",
		"-i",vpath,
		"-vf","scale=-1:480",
		"-c:v","libvpx-vp9",
		"-row-mt","1","-deadline","good","-cpu-used","0",
		"-crf","36","-b:v","0",
		"-c:a","libopus","-b:a","96k",
		"-f","webm",
		"-y",outpath+".webm"],check=True)

print("Terminated!")
