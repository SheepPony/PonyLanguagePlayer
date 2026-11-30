import sys
import json
import html
import threading
import http.server
import math
import subprocess
import os
import random

import renderer_common

jpath = sys.argv[1]
print("Read JSON at",jpath)
assert jpath.endswith(".json")
with open(jpath,"r",encoding="utf-8") as f:
	jdat = json.load(f)
print("  Loaded!")

vpath = jdat["input_file"] #sys.argv[2]
print("Read video at",vpath)
#with open(vpath,"rb") as f:
#	vdat = f.read()
TMPFILE_PATH="/tmp/ramdisk0/HSTT_Renderer_tmpout.mp4"
print("  Remuxing...")
subprocess.run(
	["ffmpeg",
	 "-hide_banner", "-loglevel", "error",
	 "-i",vpath,
	 "-c:v","copy",
	 "-c:a","copy",
	 "-f","mp4",
	 "-y",TMPFILE_PATH],check=True)
with open(TMPFILE_PATH,"rb") as f:
	vdat = f.read()
os.remove(TMPFILE_PATH)
print("  Loaded!")

print("Build page...")

doc_encoded = renderer_common.generate_doc(jdat["grouped_lines"])

print("  Built!")

class PageServer(threading.Thread):
	def __init__(self,*args,
			  port_number=44510,
			  **kwargs):
		super().__init__(*args,**kwargs)
		self._alive=True
		self._pn=port_number
		self._last_served=0
		
		
		outer_self=self
		class ReqHandler(http.server.BaseHTTPRequestHandler):
			def log_message(self, format, *args): #STFU
				return
			def do_GET(self):
				#print("GET",self.path)
				#Send headers
				self.send_response(http.server.HTTPStatus.OK)
				self.end_headers()
				path_split=self.path.split("?")
				path=path_split[0][1:] #throw away the first /
				
				if path=="": #main page
					#Send html
					self.wfile.write(doc_encoded)
				#Favicon
				elif path=="favicon.ico":
					pass
				elif path=="video.mp4":
					self.wfile.write(vdat)
				else:
					print("  Unknown path",path)
		self._serv=http.server.ThreadingHTTPServer(('',port_number),ReqHandler)
		
	def die(self):
		if self._serv is not None:
			self._serv.shutdown()
	def run(self):
		self._serv.serve_forever()
		
PORT=random.randint(44510,44520)
print("Starting server...")
print(F"http://localhost:{PORT}")
ps=PageServer(port_number=PORT)
ps.start()
print("  Started!")

input("Enter to exit.")
ps.die()

print("Terminated!")
