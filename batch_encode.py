import subprocess
import os
import os.path
import sys

HEIGHT=480
CRF=45
ABR=96
import constants
WORKPATH = constants.workpath
if "--kr" in sys.argv:
	TARGET = "/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/PonyKR_DC"
	OUTDIR = WORKPATH+"/OUT-ENCODE_KR"
	WHITELIST = '/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/PonyKR_DC/더빙)마이 리틀 포니 - 우정은 마법 시즌'
	EXTS=None
elif "--jp" in sys.argv:
	TARGET = "/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/MLP_FiM_JP"
	OUTDIR = WORKPATH+"/OUT-ENCODE_JP"
	WHITELIST = '/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/MLP_FiM_JP/S'
	EXTS=["mp4","mkv"]
elif "--cn" in sys.argv:
	TARGET = "/media/NFS/SGSrv/ZP2/Active/ZScratch0d/puudding/G4/03 中配中字【无水印】/"
	OUTDIR = WORKPATH+"/OUT-ENCODE_CN"
	WHITELIST = '/media/NFS/SGSrv/ZP2/Active/ZScratch0d/puudding/G4/03 中配中字【无水印】/小马宝莉 第'
	EXTS=["mp4","mkv"]
elif "--de" in sys.argv:
	TARGET = WORKPATH+"/DL-GERMAN-DUB"
	OUTDIR = WORKPATH+"/OUT-ENCODE_DE"
	WHITELIST = WORKPATH+'/DL-GERMAN-DUB/S'
	EXTS=["mp4","mkv","webm"]
elif "--es" in sys.argv:
	TARGET = WORKPATH+"/DL-SPANISH-DUB"
	OUTDIR = WORKPATH+"/OUT-ENCODE_ES"
	WHITELIST = WORKPATH+'/DL-SPANISH-DUB/S'
	EXTS=["mp4","mkv","webm"]
elif "--ru" in sys.argv:
	TARGET = WORKPATH+"/DL-RUSSIAN-DUB"
	OUTDIR = WORKPATH+"/OUT-ENCODE_RU"
	WHITELIST = WORKPATH+'/DL-RUSSIAN-DUB/S'
	EXTS=["mp4","mkv","webm"]
elif "--nl" in sys.argv:
	TARGET = WORKPATH+"/DL-DUTCH-DUB"
	OUTDIR = WORKPATH+"/OUT-ENCODE_NL"
	WHITELIST = WORKPATH+'/DL-DUTCH-DUB/S'
	EXTS=["mp4","mkv","webm"]
elif "--fr" in sys.argv:
	TARGET = WORKPATH+"/DL-FRENCH-DUB"
	OUTDIR = WORKPATH+"/OUT-ENCODE_FR"
	WHITELIST = WORKPATH+'/DL-FRENCH-DUB/S'
	EXTS=["mp4","mkv","webm"]
elif "--en" in sys.argv:
	TARGET = "/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/MLP_FiM_1080iT-AU-US"
	OUTDIR = WORKPATH+"/OUT-ENCODE_EN"
	WHITELIST = '/media/NFS/SGSrv/ZP2/Archives/2_CrucialArchives/FiM/MLP_FiM_1080iT-AU-US/S'
	EXTS=["mp4","mkv"]
else:
	0/0

if "--not-nice" not in sys.argv:
	print("Re-nicing self to Niceness +18")
	import os
	os.nice(18)

input_filepaths=[]
for dp,dns,fns in os.walk(TARGET):
	for fn in fns:
		ifp=os.path.join(dp,fn)
		if not ifp.startswith(WHITELIST):
			continue
		input_filepaths.append(ifp)

input_filepaths.sort()

for ifp in input_filepaths:
	# In Dir Path
	idp = os.path.split(ifp)[0]
	
	# Rel File Path
	rfp = os.path.relpath(ifp,TARGET)
	# Rel Dir Path
	rdp = os.path.relpath(idp,TARGET)
	# Out Dir Path
	odp = os.path.join(OUTDIR,rdp)
	# Out File Base
	ofb = os.path.join(OUTDIR,rfp)
	# Out File Identifier, Out File eXt
	ofi,ofx = os.path.splitext(ofb)
	# Out File Path
	ofp=ofi+F"_ReEnc-VP9-{HEIGHT}p-CRF{CRF}+OPUS{ABR}.webm"
	# Temp File Path
	tfp = ofi+F"_ReEnc-VP9-{HEIGHT}p-CRF{CRF}+OPUS{ABR}_TEMP.webm"
	
	if os.path.exists(tfp):
		print("Remove Tempfile",tfp)
		os.remove(tfp)
	
	if os.path.exists(ofp):
		print("Skip existing",rfp)
		continue
	
	if EXTS is not None:
		if ofx[1:].lower() in EXTS:
			pass
		else:
			continue
	
	os.makedirs(odp,exist_ok=True)
	
	print("Encode",ifp)
	print("To",ofp)
	subprocess.run(
		["ffmpeg",
		"-hide_banner", "-loglevel", "error","-stats",
		"-i",ifp,
		"-vf",F"scale=-1:{HEIGHT}",
		"-af", "aformat=channel_layouts=7.1|5.1|stereo",
		"-c:v","libvpx-vp9",
		"-row-mt","1","-deadline","good","-cpu-used","0",
		"-crf",str(CRF),"-b:v","0",
		"-c:a","libopus","-b:a",F"{ABR}k",
		"-f","webm",
		"-y",tfp],check=True)
	
	print("Renaming")
	os.rename(tfp,ofp)
