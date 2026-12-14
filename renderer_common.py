import sys
import json
import html
import threading
import http.server
import math
import subprocess
import os
import random

def generate_doc(
		grouped_lines,
		video_path="video.mp4",
		video_mimetype="video/mp4",
		language="SC",
		title="???"):
	
	if language == "SC":
		font="Noto Sans SC"
		font_url="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@100..900&display=swap"
		langcode="zh-CN"
	elif language=="KR":
		font="Noto Sans KR"
		font_url="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@100..900&display=swap"
		langcode="ko-KR"
	elif language=="JP":
		font="Noto Sans JP"
		font_url="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@100..900&display=swap"
		langcode="ja-JP"
	elif language in ("DE","ES","RU","NL","FR","EN"):
		font="Noto Sans"
		font_url="https://fonts.googleapis.com/css2?family=Noto+Sans:ital,wght@0,100..900;1,100..900&display=swap"
		if language=="DE":
			langcode="de"
		elif language=="ES":
			langcode="es"
		elif language=="RU":
			langcode="ru"
		elif language=="NL":
			langcode="nl"
		elif language=="FR":
			langcode="fr"
		elif language=="EN":
			langcode="en"
		else:
			0/0
	else:
		0/0
	
	css='''
	*{
		padding:0;
		margin:0;
	}
	body{\n'''
	css+=F'font-family: "{font}";\n'
	css+='''
		font-size:16px;
		width:100%;
		height:100%;
		background:#444;
	}
	#root-container{
		position:absolute;
		inset:0;
		padding:0.5em;
		display:flex;
		flex-direction:column;
		align-items:stretch;
		justify-content:flex-start;
		gap:0.5em;
	}
	#headers{
		flex-grow:0;
		flex-shrink:0;
		color: #FFF;
		font-size:0.8em;
		text-align:left;
		padding-left:0.5em;
		padding-right:0.5em;
	}
	#header-line1{
		font-size: 1.2em;
		font-weight:700;
	}
	#content-container{
		display:flex;
		flex-direction:row-reverse;
		align-items:stretch;
		justify-content:space-around;
		gap:0.5em;
		flex-grow:1;
		flex-shrink:1;
		min-height:0; /* idk */
	}
	#vcol{
		width:min(50vw,50em);
		flex-shrink:0;
		flex-grow:0;
		display:flex;
		flex-direction:column;
		gap:0.5em;
	}
	#vplayer{
		width:100%;
		aspect-ratio: calc( 16 / 9 );
		flex-shrink:0;
		flex-grow:0;
	}
	#controls-container{
		border: 1px solid black;
		background:#BBB;
		flex-grow:0;
		flex-shrink:0;
		padding:0.5em;
		display:flex;
		flex-direction:row;
		flex-wrap:wrap;
		gap:0.2em;
		align-items: flex-start;
		justify-content: flex-start;
		align-content: flex-start;
	}
	#sliders-container{
		border: 1px solid black;
		background:#BBB;
		flex-grow:0;
		flex-shrink:0;
		padding:0.5em;
		display:flex;
		flex-direction:column;
		align-items:stretch;
	}
	#sliders-container > div{
		display:flex;
		flex-direction:row;
		justify-content:flex-start;
		align-items:center;
		gap:0.2em;
	}
	#sliders-container > div > input{
		flex-grow:1;
	}
	#sliders-container > div > div:first-child{
		width:7em;
		text-align:left;
	}
	#sliders-container > div > div:last-child{
		width:4em;
		text-align:right;
	}
	#stats-container{
		flex-shrink:0;
		flex-grow:1;
		border: 1px solid black;
		background:#AAA;
		color: #333;
		padding:0.5em;
	}
	#groups-container{
		flex-shrink:1;
		flex-grow:1;
		height:100%;
		display:flex;
		flex-direction:column;
		align-items:stretch;
		gap:0.5em;
		overflow:scroll;
	}
	.group-entry{
		border: 2px solid transparent;
		padding-left:0.4em;
		padding-top:0.2em;
		padding-bottom:0.4em;
		padding-right:0.4em;
		background:#EEE;
		display:flex;
		flex-direction:column;
		align-items:stretch;
		gap:0.2em;
	}
	.group-entry:not(.ge-active){
		opacity:0.7;
	}
	.group-entry.ge-active{
		border: 2px solid red;
	}
	.group-entry.ge-playing{
		background:#FDD;
	}
	.time-line{
		font-size:1.0em;
		font-weight:700;
	}
	.lines-container{
		display:flex;
		flex-direction:row;
		align-items:center;
		gap:0.2em;
	}
	.lc-btn{
		flex-grow:0;
		flex-shrink:0;
		width:2.0em;
		height:2.0em;
		border: 1px solid black;
		background:#333;
		color:#EEE;
		cursor:pointer;
		display:flex;
		align-items:center;
		justify-content:center;
		font-weight:700;
	}
	.lc-btn span{
		transform: scale(1.8) translateY(-0.1em);
	}
	.lc-btn.lc-range span{
		transform: scale(1.6) translateY(-0.1em);
	}
	.lc-btn.lc-play span{
		transform: scale(1.8) translateY(-0.12em);
	}
	.lc-btn.lc-jump span{
		transform: scale(1.8) translateY(0.0em);
	}
	.lines-list{
		display:flex;
		flex-grow:1;
		flex-shrink:1;
		flex-direction:column;
		align-items:stretch;
		font-size:1.2em;
	}
	.button{
		cursor:pointer;
		font-weight:700;
		padding:0.2em;
		border-radius:0.1em;
		border: 1px solid black;
		background:#EEE;
		user-select: none;
	}
	'''
	doc=[]
	doc.append('<!DOCTYPE html>')
	doc.append('<head>')
	doc.append('<meta charset="UTF-8">')
	doc.append(F'<title>Pony Language Player: {title}</title>')
	doc.append('<style>\n'+css+'\n</style>')
	doc.append('<link rel="preconnect" href="https://fonts.googleapis.com">')
	doc.append('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>')
	doc.append(F'<link href="{font_url}" rel="stylesheet">')
	


	doc.append('</head>')
	doc.append(F'<body lang="{langcode}">')
	doc.append('<div id="root-container">')
	
	# headers
	doc.append('<div id="headers">')
	doc.append('<div style="font-size:1.5em;">')
	doc.append('<span style="font-weight:700;">Pony Language Player: </span>')
	doc.append(F'<span style="">{title}</span>')
	doc.append('</div>')
	doc.append('<div>Subtitles are automatically generated with an OCR or Speech-to-Text, and WILL contain errors.</div>')
	doc.append('<div>Keyboard: [F] Extend Loop Range / [G] Previous Line / [H] Replay Current Loop / [J] Next Line</div>')
	doc.append('</div>')
	
	doc.append('<div id="content-container">')
	
	doc.append('<div id="vcol">')
	
	doc.append('<video id="vplayer" controls>')
	doc.append(F'<source src="{video_path}" type="{video_mimetype}">')
	doc.append('</video>')
	
	doc.append('<div id="controls-container">')
	doc.append('<div class="button" onclick="video_free();">Free-Play Video</div>')
	doc.append('<div class="button" onclick="video_jog(-5.0);">-5s</div>')
	doc.append('<div class="button" onclick="video_jog(-1.0);">-1s</div>')
	doc.append('<div class="button" onclick="video_jog(+1.0);">+1s</div>')
	doc.append('<div class="button" onclick="video_jog(+5.0);">+5s</div>')
	doc.append('</div>') #controls-container
	
	doc.append('<div id="sliders-container">')
	
	doc.append('<div>')
	doc.append('<div>Video Speed</div>')
	doc.append('<input type="range" id="video-speed-slider" name="speed" min="4" max="30" />')
	doc.append('<div id="video-speed-display"></div>')
	doc.append('</div>')
	
	doc.append('<div>')
	doc.append('<div>Start Padding</div>')
	doc.append('<input type="range" id="start-padding-slider" name="start-pad" min="-50" max="100" />')
	doc.append('<div id="start-padding-display"></div>')
	doc.append('</div>')
	
	doc.append('<div>')
	doc.append('<div>End Padding</div>')
	doc.append('<input type="range" id="end-padding-slider" name="end-pad" min="-50" max="100" />')
	doc.append('<div id="end-padding-display"></div>')
	doc.append('</div>')
	
	doc.append('</div>') #sliders-container
	
	doc.append('<div id="stats-container">')
	doc.append('</div>') #stats-container
	
	doc.append('</div>') #vcol
	
	
	doc.append('<div id="groups-container">')

	def fmt_time(t):
		m = math.floor(t/60)
		s= t- m*60
		return F"{m:02d}:{s:04.1f}"

	embed_json='['
	gid=0
	for g in grouped_lines:
		gid+=1
		st=fmt_time(g["start"])
		et=fmt_time(g["end"])
		divid=F"G{gid:04d}"
		
		
		embed_json+=json.dumps({
			"start":g["start"],
			"end":g["end"],
			"groupID":divid})+",\n"
		
		doc.append(F'<div class="group-entry" id="{divid}">')
		
		doc.append('<div class="time-line">')
		doc.append(st+" ~ "+et)
		doc.append('</div>')
		
		doc.append('<div class="lines-container">')
		doc.append('<div class="lc-btn lc-jump" title="Jump"><span>↶</span></div>')
		
		doc.append('<div style="width:0.1em;"></div>')
		
		doc.append('<div class="lc-btn lc-range lc-s" title="Loop Single"><span>1</span></div>')
		doc.append('<div class="lc-btn lc-range lc-a" title="Loop Start Here"><span>A</span></div>')
		doc.append('<div class="lc-btn lc-range lc-b" title="Loop End Here"><span>B</span></div>')
		
		doc.append('<div style="width:0.1em;"></div>')
		
		doc.append('<div class="lc-btn lc-transport lc-loop" title="Loop Forever"><span>⟳</span></div>')
		doc.append('<div class="lc-btn lc-transport lc-play" title="Play Once"><span>⇥</span></div>')
		
		doc.append('<div style="width:0.2em;"></div>')
		doc.append('<div class="lines-list">')
		for l in g["texts"]:
			doc.append('<div class="line-entry">')
			doc.append(html.escape(l))
			doc.append('</div>')
		doc.append('</div>')
		doc.append('</div>')
		
		doc.append('</div>')
	doc.append('</div>') #groups-container
	doc.append('</div>') #content-container
	doc.append('</div>') #root-container
	

	embed_json+=']'

	js=''
	js+=F'let data={embed_json};\n'
	js+= 'let vplayer = document.getElementById("vplayer");\n'
	js+= 'let stats_div = document.getElementById("stats-container");\n'
	js+= 'let group_index_start=0;\n'
	js+= 'let group_index_end=0;\n'
	js+= 'let play_mode="FREE";\n'
	js+= 'let video_pad_start=0.10;\n'
	js+= 'let video_pad_end=0.10;\n'
	js+='''
	let videoSpeedDisplay = document.getElementById("video-speed-display");
	let startPaddingDisplay = document.getElementById("start-padding-display");
	let endPaddingDisplay = document.getElementById("end-padding-display");
	let inputSpeedDisplay = document.getElementById("input-speed-display");
	function update_status(){
		stats_div.innerHTML=
			"Play Mode "+play_mode+"<br>"+
			"Video Time "+vplayer.currentTime.toFixed(2)+"<br>";
			
		startPaddingDisplay.innerHTML = (video_pad_start*1000).toFixed(0)+"ms";
		endPaddingDisplay.innerHTML = (video_pad_end*1000).toFixed(0)+"ms";
		videoSpeedDisplay.innerHTML = (vplayer.playbackRate*100).toFixed(0)+"%";
	}
	update_status();
	'''
	js+='''
	let lastPlayingGroupIndex=0;
	vplayer.addEventListener("timeupdate",(e)=>{
		let t=vplayer.currentTime;
		let tStart = data[group_index_start].start;
		let tEnd = data[group_index_end].end;
		if (play_mode=="FREE"){
			//nothing
		}else if (play_mode=="SINGLE"){
			if (!vplayer.paused){
				if (t>(tEnd+video_pad_end)){
					vplayer.currentTime=(tEnd+tStart)/2;
					vplayer.pause()
				}
			}
		}else if (play_mode=="LOOP"){
			if (t>(tEnd+video_pad_end)){
				vplayer.currentTime=(tStart-video_pad_start);
			}
		}
		
		// If in LOOP or SINGLE mode, hold t at the end for a second.
		// This stops annoying split-second flashes at loop points.
		// Same with the beginning of the loop, only for LOOP mode.
		// Kinda hacky, there's probably a better way.
		let playingT=t;
		if ((play_mode=="LOOP") || (play_mode=="SINGLE")){
			if ((tEnd<playingT) && (playingT<(tEnd+1.0))) playingT=tEnd-0.001;
		}
		if (play_mode=="LOOP"){
			if (((tStart-1.0)<playingT) && (playingT<tStart)) playingT=tStart+0.001;
		}
		if (lastPlayingGroupIndex!==null){
			document.getElementById(
				data[lastPlayingGroupIndex].groupID).classList.remove("ge-playing");
		}
		let playingGroupIndex = timeToGroupIndex(playingT);
		if (playingGroupIndex!==null){
			document.getElementById(
				data[playingGroupIndex].groupID).classList.add("ge-playing");
		}
		lastPlayingGroupIndex=playingGroupIndex;
		
		update_status();
	});
	'''
	js+='''
	function set_group_range(a,b){
		if (a<0) a=0;
		if (a>=data.length) a=data.length-1;
		if (b<0) b=0;
		if (b>=data.length) b=data.length-1;
		
		for(let i=group_index_start;i<=group_index_end;i++){
			let g=data[i];
			let gdiv=document.getElementById(g.groupID);
			gdiv.classList.remove("ge-active");
		}
		
		group_index_start=a;
		group_index_end=b;
		
		for(let i=group_index_start;i<=group_index_end;i++){
			let g=data[i];
			let gdiv=document.getElementById(g.groupID);
			gdiv.classList.add("ge-active");
		}
	}
	function set_group_idx(idx){
		set_group_range(idx,idx);
	}
	set_group_idx(0);

	function set_group_start(idx){
		if (idx>group_index_end){
			set_group_range(idx,idx);
		}else{
			set_group_range(idx,group_index_end);
		}
	}
	function set_group_end(idx){
		if (idx<group_index_start){
			set_group_range(idx,idx);
		}else{
			set_group_range(group_index_start,idx);
		}
	}
	'''
	js+='''
	function timeToGroupIndex(t){
		return ttgiBS(t,0,data.length-1);
	}
	function ttgiBS(t,lowIndex,highIndex){ 
		// Result will be in between low and high, both inclusive!
		if (lowIndex>highIndex) return null;
		
		let centerIndex=Math.round((lowIndex+highIndex)/2);
		let centerGroup=data[centerIndex];
		
		if (t<centerGroup.start)
			return ttgiBS(t,lowIndex,centerIndex-1);
		else if (t>centerGroup.end)
			return ttgiBS(t,centerIndex+1,highIndex);
		else return centerIndex;
	}
	'''
	js+='''
	function lcBtnPlay(i){
		if ((i<group_index_start) || (i>group_index_end)){
			set_group_idx(i);
		}
		
		let g=data[group_index_start];
		vplayer.play();
		if (vplayer.currentTime > (g.start-video_pad_start)){
			vplayer.currentTime = (g.start-video_pad_start);
		}
		play_mode="SINGLE";
		update_status();
	}
	function lcBtnJump(i){
		let g=data[i];
		vplayer.currentTime = (g.start-video_pad_start);
		update_status();
	}
	function lcBtnLoop(i){
		if ((i<group_index_start) || (i>group_index_end)){
			set_group_idx(i);
		}
		let g=data[group_index_start];
		vplayer.play();
		if (vplayer.currentTime > (g.start-video_pad_start)){
			vplayer.currentTime = (g.start-video_pad_start);
		}
		play_mode="LOOP";
		update_status();
	}
	function lcBtnA(i){
		set_group_start(i);
		update_status();
	}
	function lcBtnB(i){
		set_group_end(i);
		update_status();
	}
	function lcBtnS(i){
		set_group_idx(i);
	}
	for (let i=0;i<data.length;i++){
		let g=data[i];
		let play_btn=document.querySelector("#"+g.groupID+" .lc-play");
		play_btn.addEventListener("click",()=>{lcBtnPlay(i);});
		
		let jump_btn=document.querySelector("#"+g.groupID+" .lc-jump");
		jump_btn.addEventListener("click",()=>{lcBtnJump(i);});
		
		let loop_btn=document.querySelector("#"+g.groupID+" .lc-loop");
		loop_btn.addEventListener("click",()=>{lcBtnLoop(i);});
		
		let a_btn=document.querySelector("#"+g.groupID+" .lc-a");
		a_btn.addEventListener("click",()=>{lcBtnA(i);});
		let b_btn=document.querySelector("#"+g.groupID+" .lc-b");
		b_btn.addEventListener("click",()=>{lcBtnB(i);});
		let s_btn=document.querySelector("#"+g.groupID+" .lc-s");
		s_btn.addEventListener("click",()=>{lcBtnS(i);});
	}
	'''
	js+='''
	function video_free(){
		play_mode="FREE";
		vplayer.play();
		update_status();
	}
	'''
	js+='''
	function video_jog(delta){
		vplayer.currentTime = vplayer.currentTime+delta;
		update_status();
	}
	'''
	js+='''
	function video_set_speed(s){
		vplayer.playbackRate = s;
		update_status();
	}
	'''
	js+='''
	function keyF(s){
		set_group_start(group_index_start-1);
		lcBtnPlay(group_index_start);
	}
	function keyG(s){
		lcBtnPlay(group_index_start-1);
	}
	function keyH(s){
		lcBtnPlay(group_index_start);
	}
	function keyJ(s){
		lcBtnPlay(group_index_end+1);
	}
	'''
	js+='''
	document.addEventListener('keyup', (e) => {
	let k=e.key;
	if (k=="j") keyJ();
	else if (k=="h") keyH();
	else if (k=="g") keyG();
	else if (k=="f") keyF();
	else console.log(k);
	});
	'''
	
	js+='''
	let videoSpeedSlider = document.getElementById("video-speed-slider");
	
	videoSpeedSlider.value=20;
	videoSpeedSlider.addEventListener("input",()=>{
		video_set_speed(videoSpeedSlider.valueAsNumber/20);
		update_status();
	});
	'''
	
	js+='''
	let startPaddingSlider = document.getElementById("start-padding-slider");
	startPaddingSlider.value=video_pad_start*100;
	startPaddingSlider.addEventListener("input",()=>{
		video_pad_start = startPaddingSlider.value/100;
		update_status();
	});
	'''
	js+='''
	let endPaddingSlider = document.getElementById("end-padding-slider");
	endPaddingSlider.value=video_pad_end*100;
	endPaddingSlider.addEventListener("input",()=>{
		video_pad_end = endPaddingSlider.value/100;
		update_status();
	});
	'''

	doc.append(F'<script>\n{js}\n</script>')
	doc.append('</body>')
	doc.append('</html>')

	doc_encoded=("\n".join(doc)).encode("utf-8")
	
	return doc_encoded
