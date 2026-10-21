import subprocess
import PIL.Image
import json
import io
import time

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
	
def get_video_frames(*,
		filepath,start_second,
		framecount,fps=10):
	'''
	If Source video is 60FPS, and
	called with start_second=5, fps=10 and framecount=10,
	
	len(result) will be 10
	result[0] will be Frame #300
	result[-1]=result[10] will be Frame #354
	'''
	
	if framecount>100:
		raise ValueError("Requested more than 100 frames at once!")
	data=subprocess.check_output(
		["ffmpeg",
		 "-hide_banner", "-loglevel", "error",
		 "-ss",str(start_second),
		 "-i",filepath,
		 #"-r",str(fps), # this produces an incorrect frame count? idk why
		 "-vf",F"fps={fps}:round=up",
		 "-frames:v",str(framecount),
		 "-c:v","bmp",
		 "-f","image2pipe","-"])
	
	while data:
		if data[:2] != b'BM':
			raise ValueError("BMP Header Magic not found!")
		size = int.from_bytes(data[2:6],byteorder="little")
		if size > len(data):
			raise ValueError("BMP data early cutoff?")
		frame = data[:size]
		data=data[size:]
		bio = io.BytesIO(frame)
		yield PIL.Image.open(bio)
	
def ffprobe(fp):
	args=[
		"ffprobe",
		"-v","quiet",
		"-print_format","json",
		"-show_format","-show_streams",
		fp]
	return json.loads(subprocess.check_output(args).decode())

if __name__=="__main__":
	print("EXF")
	n=0
	for f in get_video_frames(
			filepath="test2.mp4",
			start_second=5.0,
			fps=10,framecount=10):
		f.save(F"_{n:04d}.png")
		n+=1
	print("OK")
	
	st=time.monotonic()
	n=0
	for f in get_video_frames(
			filepath="test.mp4",
			start_second=5.0,
			fps=10,framecount=50):
		n+=1
	dt=time.monotonic()-st
	print("Seq",dt)
	print("Got",n,"frames")
	
	st=time.monotonic()
	for i in range(50):
		get_video_frame("test.mp4",5+i*0.1)
	dt=time.monotonic()-st
	print("Indiv",dt)
