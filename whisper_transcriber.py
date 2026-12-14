
import sys
import json
import os.path
import subprocess


# pip install openai-whisper
import whisper


import srt

# Lang list
# https://github.com/openai/whisper/blob/c0d2f624c09dc18e709e37c2ad90c039a4eb72a2/whisper/tokenizer.py#L10
import constants
WORKPATH = constants.workpath
if "--kr" in sys.argv:
	TARGET = "/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/PonyKR_DC"
	OUTDIR = WORKPATH+"/OUT-TRANSCRIBE_KR"
	WHITELIST = '/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/PonyKR_DC/더빙)마이 리틀 포니 - 우정은 마법 시즌'
	EXTS=None
	LANG_CODE="ko"
	MODEL_ID="large"
elif "--jp" in sys.argv:
	TARGET = "/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/MLP_FiM_JP"
	OUTDIR = WORKPATH+"/OUT-TRANSCRIBE_JP"
	WHITELIST = '/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/MLP_FiM_JP/S'
	EXTS=["mp4","mkv"]
	LANG_CODE="ja"
	MODEL_ID="medium"
elif "--de" in sys.argv:
	TARGET = WORKPATH+"/DL-GERMAN-DUB"
	OUTDIR = WORKPATH+"/OUT-TRANSCRIBE_DE"
	WHITELIST = WORKPATH+'/DL-GERMAN-DUB/S'
	EXTS=["mp4","mkv","webm"]
	LANG_CODE="de"
	MODEL_ID="medium"
elif "--es" in sys.argv:
	TARGET = WORKPATH+"/DL-SPANISH-DUB"
	OUTDIR = WORKPATH+"/OUT-TRANSCRIBE_ES"
	WHITELIST = WORKPATH+'/DL-SPANISH-DUB/S'
	EXTS=["mp4","mkv","webm"]
	LANG_CODE="es"
	MODEL_ID="medium"
elif "--ru" in sys.argv:
	TARGET = WORKPATH+"/DL-RUSSIAN-DUB"
	OUTDIR = WORKPATH+"/OUT-TRANSCRIBE_RU"
	WHITELIST = WORKPATH+'/DL-RUSSIAN-DUB/S'
	EXTS=["mp4","mkv","webm"]
	LANG_CODE="ru"
	MODEL_ID="medium"
elif "--nl" in sys.argv:
	TARGET = WORKPATH+"/DL-DUTCH-DUB"
	OUTDIR = WORKPATH+"/OUT-TRANSCRIBE_NL"
	WHITELIST = WORKPATH+'/DL-DUTCH-DUB/S'
	EXTS=["mp4","mkv","webm"]
	LANG_CODE="nl"
	MODEL_ID="medium"
elif "--fr" in sys.argv:
	TARGET = WORKPATH+"/DL-FRENCH-DUB"
	OUTDIR = WORKPATH+"/OUT-TRANSCRIBE_FR"
	WHITELIST = WORKPATH+'/DL-FRENCH-DUB/S'
	EXTS=["mp4","mkv","webm"]
	LANG_CODE="fr"
	MODEL_ID="medium"
else:
	0/0

if "--not-nice" not in sys.argv:
	print("Re-nicing self to Niceness +18")
	import os
	os.nice(18)


def transcribe(target_file,output_srt):

	TMP_WAVFILE_PATH="/tmp/whisper_temp.wav"

	target=target_file

	fbase,fname=os.path.split(target)
	fpure,fext=os.path.splitext(fname)
	out_fn=fpure+"_AiTranscribeV2.srt"
	if "--output-here" in sys.argv:
		out_fp="./"+out_fn
	else:
		out_fp=os.path.join(fbase,out_fn)
	print("Transcribe:",fname)
	print("To:",out_fn)

	wavefile=target
	if fext.lower() != ".wav":
		print("Convert to WAV...")
		subprocess.run( #TODO resample to 16k?
			["ffmpeg",
			 "-hide_banner", "-loglevel", "error","-stats",
			 "-i",target,
			 "-y",TMP_WAVFILE_PATH],
			check=True)
		wavefile=TMP_WAVFILE_PATH

	#model_id = "openai/whisper-small.en"


	model = whisper.load_model(MODEL_ID)

	print("Running model... (be patient!)")

	result = model.transcribe(
		word_timestamps=True,
		language=LANG_CODE,
		audio=TMP_WAVFILE_PATH,
		fp16=False
	)

	print("Consolidating",len(result["segments"]),"chunks...")
	consolidated=[]

	all_words=[]
	segN=0
	for seg in result["segments"]:
		segN+=1
		sos=True
		for w in seg["words"]:
			w["segment_index"]=segN
			w["start_of_segment"]=sos
			all_words.append(w)
			#print(repr(w))
			sos=False

	for w in all_words:
		sec_s=w["start"]
		sec_e=w["end"]
		text=w["word"]
		segment_index=w["segment_index"]
		sos=w["start_of_segment"]
		
		sos_marker = ">" if sos else "|"
		#print(F"[{segment_index:4d}] {sos_marker} {sec_s:.2f} -> {sec_e:.2f} : {text}")
		if sec_e is None:
			print("Null End time:",text,sec_s)
			sec_e=sec_s

		start_new=False
		if consolidated:
			if sos:
				start_new=True
			elif sec_s-consolidated[-1]["end_t"]>0.25:
				start_new=True
			elif consolidated[-1]["text"].endswith("."):
				start_new=True
			elif consolidated[-1]["text"].endswith("?"):
				start_new=True
			elif consolidated[-1]["text"].endswith("!"):
				start_new=True
			elif consolidated[-1]["text"].endswith(","):
				linelen=consolidated[-1]["end_t"]-consolidated[-1]["start_t"]
				if linelen>2.0:
					start_new=True
		else:
			start_new=True

		if start_new:
			consolidated.append({"start_t":sec_s,"end_t":None,"text":""})

		consolidated[-1]["end_t"]=sec_e
		consolidated[-1]["text"]+=text

	print("Consolidated into",len(consolidated),"sentences.")
	n=0
	res=''
	last_t=0
	srt_lines=[]
	for c in consolidated:

		sec_s=c["start_t"]
		overlap=last_t-sec_s
		if overlap>0.5:
			print(F"Major overlapping! went from {last_t:.2f} to {sec_s:.2f}")
		if overlap>0:
			sec_s=last_t

		sec_e=c["end_t"]
		text=c["text"].strip()

		last_t=sec_e
		
		srt_lines.append(
			srt.SrtLine(
				start_seconds=sec_s,
				end_seconds=sec_e,
				text=text))


	print("Write sub file...")
	with open(output_srt,"w",encoding="utf-8") as f:
		f.write(srt.compile_srt(srt_lines))


	if os.path.exists(TMP_WAVFILE_PATH):
		print("Delete temp file...")
		os.remove(TMP_WAVFILE_PATH)

	print("Done!\n")





input_filepaths=[]
for dp,dns,fns in os.walk(TARGET):
	for fn in fns:
		ifp=os.path.join(dp,fn)
		if not ifp.startswith(WHITELIST):
			continue
		input_filepaths.append(ifp)

input_filepaths.sort()

for ifp in input_filepaths:
	idp = os.path.split(ifp)[0]
	
	rfp = os.path.relpath(ifp,TARGET)
	rdp = os.path.relpath(idp,TARGET)
	odp = os.path.join(OUTDIR,rdp)
	ofb = os.path.join(OUTDIR,rfp)
	ofi,ofx = os.path.splitext(ofb)
	ofp=ofi+"_WhisperTranscribe-v01.srt"
	
	if os.path.exists(ofp):
		print("Skip existing",rfp)
		continue
	
	if EXTS is not None:
		if ofx[1:].lower() in EXTS:
			pass
		else:
			continue
	
	print()
	os.makedirs(odp,exist_ok=True)
	
	transcribe(ifp,ofp)
	
	print("Check file exist")
	assert os.path.exists(ofp)
	print("ALL OK!")
	
	
	
print("Program exiting successfully.")

