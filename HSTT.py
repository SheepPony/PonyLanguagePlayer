import PIL.Image
import PIL.ImageChops
import PIL.ImageFilter

import colorsys
import numpy
import subprocess
import io
import math
import time
import os
import os.path
import json
import dataclasses
import sys

@dataclasses.dataclass
class ExtractionQuirks:
	final_bg_white:bool = False
	text_expansion_blur:int = 2
	text_expansion_cutoff:int = 16
	vscut_vthresh:int = 250
	vscut_sthresh:int = 16
	extra_median_filter:bool = False
quirk_g4_sub=ExtractionQuirks(
		final_bg_white=False,
		text_expansion_blur=10,
		text_expansion_cutoff=48,
		vscut_vthresh=252,
		extra_median_filter=True)
quirk_g4_dub = ExtractionQuirks()

print("HardSubToText")
print()

print("Available args:")
print("  --g4-dub --g4-sub")
print("  --tesseract --paddle-ocr")
print("  --finestep --debug --leave-log")
print()

args=list(sys.argv[1:])
print(args)
def arg_consume(s):
	if s in args:
		args.remove(s)
		return True
	else:
		return False

if arg_consume("--finestep"):
	FINESTEP = True
else:
	FINESTEP = False

if arg_consume("--g4-dub"):
	IN_DIRECTORY='/media/NFS/SGSrv/ZP2/Active/ZScratch0d/puudding/G4/03 中配中字【无水印】/'
	if FINESTEP:
		OUT_DIRECTORY='OUTDIR_G4-DUB-FINE/'
	else:
		OUT_DIRECTORY='OUTDIR_G4-DUB/'
	WHITELIST='''
	/media/NFS/SGSrv/ZP2/Active/ZScratch0d/puudding/G4/03 中配中字【无水印】/小马宝莉 第1季
	'''
	QUIRKS=quirk_g4_dub
elif arg_consume("--g4-sub"):
	IN_DIRECTORY='/media/NFS/SGSrv/ZP2/Active/ZScratch0d/puudding/G4/02 英配中字【潮汐字幕组 EQCN 网络】'
	if FINESTEP:
		OUT_DIRECTORY='OUTDIR_G4-SUB-FINE/'
	else:
		OUT_DIRECTORY='OUTDIR_G4-SUB/'
	WHITELIST='''
	/media/NFS/SGSrv/ZP2/Active/ZScratch0d/puudding/G4/02 英配中字【潮汐字幕组 EQCN 网络】/Season 1【EQCN】
	'''
	QUIRKS=quirk_g4_sub
else:
	print("Supply one of: --g4-dub --g4-sub")
	sys.exit(1)

if arg_consume("--tesseract"):
	MODE = "TESSERACT"
elif arg_consume("--paddle-ocr"):
	MODE="PADDLE-OCR"
else:
	print("Supply either --tesseract or --paddle-ocr")
	sys.exit(1)

if arg_consume("--debug"):
	DEBUG = True
else:
	DEBUG = False

if arg_consume("--leave-log"):
	LEAVE_LOG = True
else:
	LEAVE_LOG = False

if args:
	print("Unconsumed args!",args)
	sys.exit(1)


if MODE=="PADDLE-OCR":
	os.nice(18)
	import pocr

def get_video_frame(fp,sec):
	so=subprocess.check_output(
		["ffmpeg",
		 "-hide_banner", "-loglevel", "error",
		 "-ss",str(sec),
		 "-i",fp,
		 "-frames:v","1",
		 "-c:v","bmp",
		 "-f","image2pipe","-"])
	bio = io.BytesIO(so)
	return PIL.Image.open(bio)

def isolate_hard_grays(img):
	THRESH = 4
	img=img.convert("RGB")
	hsv=img.convert("HSV")
	h,s,v = hsv.split()
	sf = s.point(lambda x:(x<THRESH)*255)
	vf = v.point(lambda x:(x<THRESH or x>(255-THRESH))*255)
	mlt = PIL.ImageChops.multiply(sf,vf)
	if DEBUG:
		sf.save("_91_sf.png")
		vf.save("_92_vf.png")
		mlt.save("_93_mlt.png")
	return mlt

def ffprobe(fp):
	args=[
		"ffprobe",
		"-v","quiet",
		"-print_format","json",
		"-show_format","-show_streams",
		fp]
	return json.loads(subprocess.check_output(args).decode())


time_accum=dict()
currently_in=''
current_start=-1
def START(s):
	global currently_in
	global current_start
	assert currently_in==''
	assert s != ""
	currently_in=s
	current_start=time.monotonic()
def END(s):
	global currently_in
	assert currently_in!=''
	assert s==currently_in
	dt = time.monotonic()-current_start
	if s not in time_accum:
		time_accum[s]=0
	time_accum[s]+=dt
	currently_in=''


def extract(pimg,quirks):
	# Edge Detect
	START("Edge Detect")
	ed_raw = pimg.filter(PIL.ImageFilter.FIND_EDGES)
	if DEBUG:
		ed_raw.save("_ex_01__ed_raw.png")
	END("Edge Detect")
	
	START("ED Grayscale")
	# ED Grayscale
	ed_grayscale = ed_raw.convert("HSV").getchannel("V")
	if DEBUG:
		ed_grayscale.save("_ex_02__ed_grayscale.png")
	END("ED Grayscale")
	
	START("ED Thresh")
	# EDG Thresholding
	ed_thresh = ed_grayscale.point(lambda x:(x>240)*255)
	if DEBUG:
		ed_thresh.save("_ex_03__ed_thresh.png")
	END("ED Thresh")
	
	START("PreBB Expand")
	# Expand in preparation for box blur
	expanded = PIL.Image.new("L",[ed_thresh.width+2,ed_thresh.height+2],0)
	expanded.paste(ed_thresh,[1,1])
	if DEBUG:
		expanded.save("_ex_04__expanded.png")
	END("PreBB Expand")
	
	START("Box Blur")
	# Box Blur
	blurred = expanded.filter(PIL.ImageFilter.BoxBlur(64))
	if DEBUG:
		blurred.save("_ex_05__blurred.png")
	END("Box Blur")
	
	START("Blur Result Boost")
	blur_boosted=blurred.point(lambda x:(x*16))
	if DEBUG:
		blur_boosted.save("_ex_06__blur_boosted.png")
	END("Blur Result Boost")
	
	START("Blur Threshold")
	# Blur Threshold
	blur_threshold = blur_boosted.point(lambda x:(x>64)*255)
	if DEBUG:
		blur_threshold.save("_ex_07__blur_threshold.png")
	END("Blur Threshold")
	
	START("BlurRes Invert")
	# Invert above raster
	bt_inv = blur_threshold.point(lambda x:max(128-x,0))
	END("BlurRes Invert")
	
	START("BlurRes RGBify")
	# Make RGB
	blur_threshold3 = PIL.Image.merge("RGB",[blur_threshold]*3)
	bt_inv3 = PIL.Image.merge("RGB",[bt_inv]*3)
	END("BlurRes RGBify")
	
	START("SRI Multiply")
	# Multiply with original image, rest gets grayed
	sub_region_isolate = PIL.ImageChops.multiply(pimg,blur_threshold3)
	sub_region_isolate = PIL.ImageChops.add(sub_region_isolate,bt_inv3)
	if DEBUG:
		sub_region_isolate.save("_ex_08__sub_region_isolate.png")
	END("SRI Multiply")
	
	START("Hard Gray Isolate")
	# Only hard grays
	textonly= isolate_hard_grays(sub_region_isolate)
	if DEBUG:
		textonly.save("_ex_09__textonly.png")
	END("Hard Gray Isolate")
	
	START("Text Expand")
	# Expand a bit
	text_expanded = textonly.filter(PIL.ImageFilter.BoxBlur(quirks.text_expansion_blur)).point(lambda x:(x>quirks.text_expansion_cutoff)*255)
	text_expanded3 = PIL.Image.merge("RGB",[text_expanded]*3)
	if DEBUG:
		text_expanded3.save("_ex_10__text_expanded3.png")
	END("Text Expand")
	
	
	
	START("Original Multiply")
	orig_mult = PIL.ImageChops.multiply(pimg,text_expanded3)
	if quirks.final_bg_white:
		tx_inv = text_expanded.point(lambda x:255-x)
		tx_inv3 = PIL.Image.merge("RGB",[tx_inv]*3)
		orig_mult = PIL.ImageChops.add(orig_mult,tx_inv3)
	if DEBUG:
		orig_mult.save("_ex_11__orig_mult.png")
	END("Original Multiply")
	
	
	
	START("HSV Split")
	h,s,v = orig_mult.convert("HSV").split()
	END("HSV Split")
	
	START("VS Cut")
	vcut = v.point(lambda x:(x>quirks.vscut_vthresh)*255)
	scut = s.point(lambda x:(x<quirks.vscut_sthresh)*255)
	
	vscut = PIL.ImageChops.multiply(vcut,scut)
	if DEBUG:
		vscut.save("_ex_12__vscut.png")
	END("VS Cut")
	
	final_for_ocr = vscut
	
	if quirks.extra_median_filter:
		median = vscut.filter(PIL.ImageFilter.MedianFilter(3))
		if DEBUG:
			median.save("_ex_13__median.png")
		final_for_ocr = median
	
	START("PNG Export")
	bio = io.BytesIO()
	final_for_ocr.save(bio,"PNG")
	END("PNG Export")

	START("Tesseract call")
	#print("Calling tesseract")
	cp=subprocess.run(
		["tesseract", "-l", "chi_sim","stdin","stdout"],
		input = bytes(bio.getbuffer()),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
	if cp.returncode!=0:
		print(cp.stderr.decode())
		raise Exception("Tesseract returned non-zero!")
	outstr=cp.stdout.decode("utf-8")
	outstr=outstr.replace(" ","").replace("\n","")
	END("Tesseract call")
	
	return outstr

def charbag_diff(a,b):
	allchar = set(list(a)+list(b))
	
	charcount=0
	diffsum=0
	for c in allchar:
		ac = a.count(c)
		bc = b.count(c)
		diff = abs(ac-bc)
		total = ac+bc
		
		diffsum += diff
		charcount += total
	if charcount==0:
		return 0
	return diffsum/charcount

def forcelen(s,l=40):
	if len(s)<l:
		s+=" "*((l-len(s))*2) # Make sure we erase double-width chars as well
	elif len(s)>l:
		s=s[:(l-3)]+"..."
	#assert len(s)==l
	return s
def process_video(*,
		end_t,step_t,start_t=0.0,
		out_html,in_file,
		leave_log=True,quirks=None):
	
	if quirks is None:
		quirks = ExtractionQuirks()
	
	print_output = lambda s: print(" "+forcelen(s))
	print_transient = lambda s: print(" "+forcelen(s)+"\r",end='',flush=True)
	if not leave_log:
		print_output=print_transient
	
	doc=[]
	doc.append('<!DOCTYPE html>')
	doc.append('<head>')
	doc.append('<meta charset="UTF-8">')
	doc.append('</head>')
	doc.append('<body lang="zh">')
	doc.append('<p>')

	t=start_t
	current_text=''
	current_dialog=set()
	while t<end_t:
		m=math.floor(t/60)
		s=t-(m*60)
		ts = F"{m:02d}:{s:04.1f}"
		
		START("Video Frame Get")
		img=get_video_frame(in_file,t)
		END("Video Frame Get")
		
		if MODE=="TESSERACT":
			ex=extract(img,quirks)
		elif MODE=="PADDLE-OCR":
			START("POCR Call")
			ex=pocr.recognize(img).strip().replace("\n"," ")
			END("POCR Call")
		
		START("PRINT")
		#if charbag_diff(ex,current_text)>0.2:
		if ex=='':
			print_transient(F"{ts} 0")
		elif ex != current_text:
			if charbag_diff(ex,current_text)>0.5:
				# New dialog
				current_dialog=set()
			
			# OCR may flip back and fourth.
			# If we already saw the line in the current dialog, ignore it.
			current_text=ex
			if len(current_dialog)==0: # New dialog.
				print_output(F"{ts} * {current_text}")
				doc.append(F"<br>")
				doc.append(F"{ts} {current_text}<br>")
			elif current_text in current_dialog:
				print_transient(F"{ts} X")
			else:
				print_output(F"{ts} ^ {current_text}")
				doc.append(F"{ts} {current_text}<br>")
			current_dialog.add(current_text)
			
		else:
			print_transient(F"{ts} =")

		END("PRINT")
		
		t+=step_t

	doc.append('</p>')
	doc.append('</body>')
	doc.append('</html>')

	with open(out_html,"w",encoding="utf-8") as f:
		f.write("\n".join(doc))
	
	print()


WHITELIST=[i.strip() for i in WHITELIST.split("\n") if i.strip()]
check_wl=lambda fp:(sum([fp.startswith(i) for i in WHITELIST])>0)

try:
	for bdp,dns,fns in os.walk(IN_DIRECTORY):
		#print(bdp,dns,fns)
		for dn in sorted(dns):
			dp = os.path.join(bdp,dn)
			if not check_wl(dp):
				continue
			rp = os.path.relpath(dp,IN_DIRECTORY)
			op = os.path.join(OUT_DIRECTORY,rp)
			print("DIR",dp)
			if not os.path.exists(op):
				print("Create directory",op)
				os.makedirs(op)
		
		for fn in sorted(fns):
			fp = os.path.join(bdp,fn)
			if not check_wl(fp):
				continue
			rp = os.path.relpath(fp,IN_DIRECTORY)
			pp = os.path.splitext(rp)[0]
			op = os.path.join(OUT_DIRECTORY,pp+".html")
			
			
			if os.path.exists(op):
				print("Skip existing",rp)
			else:
				st=time.monotonic()
				dur = float(ffprobe(fp)["format"]["duration"])
				print()
				print("Process video")
				print("  In Video",fp)
				print("  Out HTML",op)
				print("  Duration",dur)
				
				process_video(
					end_t=dur-20,
					step_t=(0.2 if FINESTEP else 0.5),
					out_html=op,
					in_file=fp,
					leave_log=LEAVE_LOG,
					quirks=quirk_g4_dub)
				dt=time.monotonic()-st
				print(F"Took {dt/60:.1f}min")
except KeyboardInterrupt:
	print("^C - breaking!")

time_accum=dict(sorted(list(time_accum.items()),key=lambda a:a[1],reverse=True))
for k,v in time_accum.items():
	print(F"{v:7.2f}s {k}")
