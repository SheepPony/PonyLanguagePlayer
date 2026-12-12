# Pony Language Player (PLP)

## Dependencies
pip3 install paddlepaddle==3.2.0  
pip3 install paddleocr  
pip3 install openai-whisper  

## Non-Code Dependencies
All the dub video files, of course.  
JP dub: YayPonies  
CN dub: https://mlp.puudding.top/  
KR dub: Private Source  
Others: YouTube  

## Scripts
`ytdl.py` Downloads episodes from YouTube.  
`HSTT.py` HardSubToText. Runs OCR on hardsubs and outputs an .srt. For CN dub.  
`whisper_transcriber.py` Runs Speech-To-Text and outputs an .srt. For KR and JP dub.  
`batch_encode.py` Encodes video into a 480p webm.  
`renderer_file.py` Takes all the .srt and .webm files and outputs .html files.  
`indexgen.py` Creates an index page of all the .html files.  
The scripts are rather messy. I'll clean them... soon... i think....  
Also, please note that the scripts are full of hardcoded filepaths. Don't expect them to run smoothly without modifications.  
