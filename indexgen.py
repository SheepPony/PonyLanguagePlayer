import os.path

pre='''<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Pony Language Player Directory</title>
<style>
*{padding:0;margin:0;}
body{width:100%;height:100%;font-family:sans-serif;font-size:16px;background:#DDD;}
#container{
	width:100%;
	height:100%;
	display:flex;
	flex-direction:column;
	align-items:center;
	padding:1em;
	overflow:scroll;
	gap:0.5em;
}
.text{text-align:center;color:#000;}
.strike{text-decoration:line-through;}
table{border-collapse: collapse;}
td,th{width:7em;height:2em;text-align:center;vertical-align:middle;border:1px solid black;background:#FFF;}
</style>
</head>
<body>
<div id="container">
<div class="text" style="font-size:2.0em;font-weight:700;">Pony Language Player</div>
<div class="text">A learning tool for bronies learning a language.</div>
<div class="text" style="font-size:0.8em;">Disclaimer: The subtitles are automatically generated using OCR or speech-to-text software. It <strong>WILL</strong> contain errors.</div>
<div class="text" style="font-size:0.8em;"><a href="https://github.com/SheepPony/PonyLanguagePlayer">Source Code</a></div>
<table>
<tr>
<th>Chinese</th>
<th>Japanese</th>
<th>Korean</th>
<th>German</th>
</tr>
'''
post='''


</table>
</div>
</body>
</html>'''

table=''
for s in range(1,10):
	ecount= 13 if (s==3) else 26
	for e in range(1,ecount+1):
		ecode=F"S{s}E{e:02d}"
		c=ecode+' [ZH]'
		j=ecode+' [JA]'
		k=ecode+' [KO]'
		d=ecode+' [DE]'
		
		if os.path.exists(F"./OUT-FINAL/ZH/{ecode}.html"):
			c=F'<a href="ZH/{ecode}.html">{c}</a>'
		else:
			c=F'<span class="strike">{c}</span>'
			
		if os.path.exists(F"./OUT-FINAL/JA/{ecode}.html"):
			j=F'<a href="JA/{ecode}.html">{j}</a>'
		elif s>4:
			j=''
		else:
			j=F'<span class="strike">{j}</span>'
			
		if os.path.exists(F"./OUT-FINAL/KO/{ecode}.html"):
			k=F'<a href="KO/{ecode}.html">{k}</a>'
		else:
			k=F'<span class="strike">{k}</span>'
			
		if os.path.exists(F"./OUT-FINAL/DE/{ecode}.html"):
			d=F'<a href="DE/{ecode}.html">{d}</a>'
		else:
			d=F'<span class="strike">{d}</span>'
		
		table+="<tr>"
		table+=F"<td>{c}</td>"
		table+=F"<td>{j}</td>"
		table+=F"<td>{k}</td>"
		table+=F"<td>{d}</td>"
		table+="</tr>\n"

with open("./OUT-FINAL/index.html","w") as f:
	f.write(pre+table+post)
