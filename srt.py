import dataclasses
import math
import copy

def srt_timecode_to_seconds(tc):
	h,m,s=tc.split(":")
	s=s.replace(",",".")
	return float(h)*3600+float(m)*60+float(s)

def seconds_to_srt_timecode(secraw):
	ms=math.floor(secraw*1000)%1000
	s=math.floor(secraw)
	m=s//60
	s=s%60
	h=m//60
	m=m%60
	return F"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

@dataclasses.dataclass
class SrtLine:
	start_seconds:float
	end_seconds:float
	text:str
	def clone(self):
		return copy.copy(self)

class SrtParseError(Exception):
	pass

def read_srt(s):
	lines=s.split("\n")
	
	res=[]
	this_line=SrtLine
	line_index=0
	i=0
	while i<len(lines):
		line_index+=1
		if int(lines[i])!=line_index:
			raise SrtParseError("Line index unexpected!")
		i+=1
		
		assert "-->" in lines[i]
		ts,te=lines[i].split("-->")
		ts=srt_timecode_to_seconds(ts)
		te=srt_timecode_to_seconds(te)		
		i+=1
		
		textlines=[]
		while (i<len(lines)) and (lines[i] != '') :
			textlines.append(lines[i])
			i+=1
		res.append(SrtLine(
			 start_seconds=ts,
			 end_seconds=te,
			 text="\n".join(textlines)))
		while (i<len(lines)) and (lines[i]==''):
			i+=1
	return res

def compile_srt(srt_lines):
	res=''
	line_index=0
	for sl in srt_lines:
		line_index+=1
		st=seconds_to_srt_timecode(sl.start_seconds)
		et=seconds_to_srt_timecode(sl.end_seconds)
		res+=F"{line_index}\n"
		res+=F"{st} --> {et}\n"
		if "\n\n" in sl.text:
			raise Exception("Empty line present!",repr(sl.text))
		res+=sl.text+"\n"
		res+="\n"
	return res
		
		
