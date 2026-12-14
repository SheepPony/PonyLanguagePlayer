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

def get_all_files(root):
	for dp,dns,fns in os.walk(root):
		for fn in fns:
			fp = os.path.join(dp,fn)
			yield fp

def find_substring_in_tree(root,substr):
	results=[]
	for fp in get_all_files(root):
		if substr in fp:
			results.append(fp)
	if len(results)==1:
		return results[0]
	elif len(results)==0:
		return None
	else:
		print("Multiple match for",substr,"in",root)
		0/0

import constants
WORKPATH = constants.workpath

SUBTITLE_OFFSET=0
if "--kr" in sys.argv:
	LANGCODE="KR"
	def get_video_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-ENCODE_KR",
			F"[마이 리틀 포니 {s}] {e:02d}화")
	def get_subtitle_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-TRANSCRIBE_KR",
			F"[마이 리틀 포니 {s}] {e:02d}화")
	def get_output_path(s,e):
		return WORKPATH+F"/OUT-FINAL/KO/S{s}E{e:02d}"
	def get_title(s,e):
		return F"S{s}E{e:02d} [KO]"
elif "--jp" in sys.argv:
	LANGCODE="JP"
	def get_video_path(s,e):
		return WORKPATH+F"/OUT-ENCODE_JP/S{s}/YP-1JP-{s:02d}x{e:02d}_ReEnc-VP9-480p-CRF45+OPUS96.webm"
	def get_subtitle_path(s,e):
		return WORKPATH+F"/OUT-TRANSCRIBE_JP/S{s}/YP-1JP-{s:02d}x{e:02d}_WhisperTranscribe-v01.srt"
	def get_output_path(s,e):
		return WORKPATH+F"/OUT-FINAL/JA/S{s}E{e:02d}"
	def get_title(s,e):
		return F"S{s}E{e:02d} [JA]"
elif "--cn" in sys.argv:
	LANGCODE="SC"
	def get_video_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-ENCODE_CN",
			F"{s}{e:02d} 第")
	def get_subtitle_path(s,e):
		results=[]
		for fp in get_all_files(WORKPATH+"/OUT-OCR_CN-G4-DUB"):
			if (F"{s}{e:02d} 第" in fp) and (fp.endswith(".srt")):
				results.append(fp)
		if len(results)==1:
			return results[0]
		elif len(results)==0:
			return None
		else:
			0/0
	def get_output_path(s,e):
		return WORKPATH+F"/OUT-FINAL/ZH/S{s}E{e:02d}"
	def get_title(s,e):
		return F"S{s}E{e:02d} [ZH]"
elif "--de" in sys.argv:
	LANGCODE="DE"
	def get_video_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-ENCODE_DE",
			F"S{s}E{e:02d}_")
	def get_subtitle_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-TRANSCRIBE_DE",
			F"S{s}E{e:02d}_")
	def get_output_path(s,e):
		return WORKPATH+F"/OUT-FINAL/DE/S{s}E{e:02d}"
	def get_title(s,e):
		return F"S{s}E{e:02d} [DE]"
elif "--es" in sys.argv:
	LANGCODE="ES"
	def get_video_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-ENCODE_ES",
			F"S{s}E{e:02d}_")
	def get_subtitle_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-TRANSCRIBE_ES",
			F"S{s}E{e:02d}_")
	def get_output_path(s,e):
		return WORKPATH+F"/OUT-FINAL/ES/S{s}E{e:02d}"
	def get_title(s,e):
		return F"S{s}E{e:02d} [ES]"
elif "--ru" in sys.argv:
	LANGCODE="RU"
	def get_video_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-ENCODE_RU",
			F"S{s}E{e:02d}_")
	def get_subtitle_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-TRANSCRIBE_RU",
			F"S{s}E{e:02d}_")
	def get_output_path(s,e):
		return WORKPATH+F"/OUT-FINAL/RU/S{s}E{e:02d}"
	def get_title(s,e):
		return F"S{s}E{e:02d} [RU]"
elif "--nl" in sys.argv:
	LANGCODE="NL"
	def get_video_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-ENCODE_NL",
			F"S{s}E{e:02d}_")
	def get_subtitle_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-TRANSCRIBE_NL",
			F"S{s}E{e:02d}_")
	def get_output_path(s,e):
		return WORKPATH+F"/OUT-FINAL/NL/S{s}E{e:02d}"
	def get_title(s,e):
		return F"S{s}E{e:02d} [NL]"
elif "--fr" in sys.argv:
	LANGCODE="FR"
	def get_video_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-ENCODE_FR",
			F"S{s}E{e:02d}_")
	def get_subtitle_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-TRANSCRIBE_FR",
			F"S{s}E{e:02d}_")
	def get_output_path(s,e):
		return WORKPATH+F"/OUT-FINAL/FR/S{s}E{e:02d}"
	def get_title(s,e):
		return F"S{s}E{e:02d} [FR]"
elif "--en" in sys.argv:
	LANGCODE="EN"
	def get_video_path(s,e):
		return find_substring_in_tree(
			WORKPATH+"/OUT-ENCODE_EN",
			F"-{s:02d}x{e:02d}_")
	def get_subtitle_path(s,e):
		return F"/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/YP_EN_Subtitles/{s:02d}x{e:02d}.srt"
	def get_output_path(s,e):
		return WORKPATH+F"/OUT-FINAL/EN/S{s}E{e:02d}"
	def get_title(s,e):
		return F"S{s}E{e:02d} [EN]"
	SUBTITLE_OFFSET=4.4
else:
	0/0
	
for s in range(1,10):
	ecount= 13 if (s==3) else 26
	for e in range(1,ecount+1):
		
		print(F"S{s}E{e:02d}")
		
		vpath = get_video_path(s,e)
		spath = get_subtitle_path(s,e)
		opath = get_output_path(s,e)
		title = get_title(s,e)
		
		if (vpath is None) or (spath is None) or (not os.path.exists(vpath)) or (not os.path.exists(spath)):
			print("Skip because source files missing.")
			continue
		
		if "_TEMP" in vpath:
			print("Skip because vpath has a _TEMP")
			continue
		
		print("Input SRT file at",spath)
		assert spath.endswith(".srt")
		with open(spath,"r",encoding="utf-8-sig") as f:
			sdat = f.read()
			
		sub_parsed = srt.read_srt(sdat)
		grouped_lines=[]
		for i in sub_parsed:
			grouped_lines.append({
				"start":i.start_seconds+SUBTITLE_OFFSET,
				"end":i.end_seconds+SUBTITLE_OFFSET,
				"texts":i.text.replace("<i>","").replace("</i>","").split("\n")
				})
			
		print("  SRT parsed!")
		
		print("Input video at",vpath)
		assert vpath.endswith(".webm")
		
		print("Output file at",opath+".*")
		
		op_video = opath+".webm"
		op_html = opath+".html"
		odir,oname=os.path.split(opath)
		
		if os.path.exists(op_video) or os.path.exists(op_html):
			print("Out file exists!")
			0/0
		
		if not os.path.exists(odir):
			print("Create directory")
			os.makedirs(odir)
		
		print("Copy video....")
		subprocess.run(["cp",vpath,op_video],check=True)
		
		print("Build page...")
		doc_encoded = renderer_common.generate_doc(
			grouped_lines,
			video_path=oname+".webm",
			video_mimetype="video/webm",
			language=LANGCODE,
			title=title)
		print("  Built!")

		print("Write HTML...")
		with open(op_html,"wb") as f:
			f.write(doc_encoded)

		print("Done!")
