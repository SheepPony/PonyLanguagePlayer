import os.path

import constants
WORKPATH = constants.workpath

pre='''<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Pony Language Player Directory</title>
<style>
*{padding:0;margin:0;box-sizing: border-box;}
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
table{border-collapse: collapse;font-size:14px;}
td,th{width:7em;height:2em;text-align:center;vertical-align:middle;border:1px solid black;background:#FFF;line-height:1.0;padding:0.3em;}
</style>
</head>
<body>
<div id="container">
<div class="text" style="font-size:2.0em;font-weight:700;">Pony Language Player</div>
<div class="text">A tool for bronies learning a language.</div>
<div class="text" style="font-size:0.8em;">Disclaimer: The subtitles are automatically generated using OCR or speech-to-text software. It <strong>WILL</strong> contain errors.</div>
<div class="text" style="font-size:0.8em;">Episodes will be added over time.</div>
<div class="text" style="font-size:0.8em;"><a href="https://github.com/SheepPony/PonyLanguagePlayer">Source Code</a></div>
<div class="text" style="font-size:0.7em;">English is the only one with actual human-made subtitles and should be perfect, but the sync is a bit off.<br>Chinese is accurate, but has a lot of junk data due to OCR noise.<br>Japanese is very accurate.<br>Korean is less accurate, with occasional errors.<br>I am not sure how accurate the other languages are, as I don't personally speak them.</div>
<table>
<tr>
<th>English</th>
<th>Chinese</th>
<th>Japanese</th>
<th>Korean</th>
<th>German</th>
<th>Spanish<br><span style="font-size:0.7em;">(Latin America)</span></th>
<th>Russian</th>
<th>Dutch</th>
<th>French</th>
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
		en=ecode+' [EN]'
		zh=ecode+' [ZH]'
		ja=ecode+' [JA]'
		ko=ecode+' [KO]'
		de=ecode+' [DE]'
		es=ecode+' [ES]'
		ru=ecode+' [RU]'
		nl=ecode+' [NL]'
		fr=ecode+' [FR]'
		
		if os.path.exists(WORKPATH+F"/OUT-FINAL/EN/{ecode}.html"):
			en=F'<a href="EN/{ecode}.html">{en}</a>'
		else:
			en=F'<span class="strike">{en}</span>'
			
		if os.path.exists(WORKPATH+F"/OUT-FINAL/ZH/{ecode}.html"):
			zh=F'<a href="ZH/{ecode}.html">{zh}</a>'
		else:
			zh=F'<span class="strike">{zh}</span>'
			
		if os.path.exists(WORKPATH+F"/OUT-FINAL/JA/{ecode}.html"):
			ja=F'<a href="JA/{ecode}.html">{ja}</a>'
		elif s>4:
			ja=''
		else:
			ja=F'<span class="strike">{ja}</span>'
			
		if os.path.exists(WORKPATH+F"/OUT-FINAL/KO/{ecode}.html"):
			ko=F'<a href="KO/{ecode}.html">{ko}</a>'
		else:
			ko=F'<span class="strike">{ko}</span>'
			
		if os.path.exists(WORKPATH+F"/OUT-FINAL/DE/{ecode}.html"):
			de=F'<a href="DE/{ecode}.html">{de}</a>'
		else:
			de=F'<span class="strike">{de}</span>'
		
		if os.path.exists(WORKPATH+F"/OUT-FINAL/ES/{ecode}.html"):
			es=F'<a href="ES/{ecode}.html">{es}</a>'
		else:
			es=F'<span class="strike">{es}</span>'
		
		if os.path.exists(WORKPATH+F"/OUT-FINAL/RU/{ecode}.html"):
			ru=F'<a href="RU/{ecode}.html">{ru}</a>'
		else:
			ru=F'<span class="strike">{ru}</span>'
		
		if os.path.exists(WORKPATH+F"/OUT-FINAL/NL/{ecode}.html"):
			nl=F'<a href="NL/{ecode}.html">{nl}</a>'
		else:
			nl=F'<span class="strike">{nl}</span>'
		
		if os.path.exists(WORKPATH+F"/OUT-FINAL/FR/{ecode}.html"):
			fr=F'<a href="FR/{ecode}.html">{fr}</a>'
		else:
			fr=F'<span class="strike">{fr}</span>'
		
		table+="<tr>"
		table+=F"<td>{en}</td>"
		table+=F"<td>{zh}</td>"
		table+=F"<td>{ja}</td>"
		table+=F"<td>{ko}</td>"
		table+=F"<td>{de}</td>"
		table+=F"<td>{es}</td>"
		table+=F"<td>{ru}</td>"
		table+=F"<td>{nl}</td>"
		table+=F"<td>{fr}</td>"
		table+="</tr>\n"


with open(WORKPATH+"/OUT-FINAL/index.html","w") as f:
	f.write(pre+table+post)
