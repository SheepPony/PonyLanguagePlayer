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
import srt

srtf = sys.argv[1]
print("Read SRT file at",srtf)
assert srtf.endswith(".srt")
with open(srtf,"r",encoding="utf-8") as f:
	sdat = f.read()
	
sub_parsed = srt.read_srt(sdat)
grouped_lines=[]
for i in sub_parsed:
	grouped_lines.append({
		"start":i.start_seconds,
		"end":i.end_seconds,
		"texts":[i.text]
		})
	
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
