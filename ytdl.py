import time
import subprocess
import os
import os.path
import random
import sys

import constants
WORKPATH = constants.workpath
if "--de" in sys.argv:
	outpath=WORKPATH+"/DL-GERMAN-DUB"
	# https://www.youtube.com/@FriendshipIsMagicDeutsch
	targets='''
	S1E01 https://www.youtube.com/watch?v=qGbHZjFpzDo
	S1E02 https://www.youtube.com/watch?v=Z3CJbPAEE9s
	S1E03 https://www.youtube.com/watch?v=qpNnk09Ik9U
	S1E04 https://www.youtube.com/watch?v=cGI4tGbIdFw
	S1E05 https://www.youtube.com/watch?v=o8xhhAodDi8
	S1E06 https://www.youtube.com/watch?v=rR4mV19bhsI
	S1E07 https://www.youtube.com/watch?v=P_9u6j36wYw
	S1E08 https://www.youtube.com/watch?v=pDuPA5MDiPM
	S1E09 https://www.youtube.com/watch?v=EJNawPQoVVg
	S1E10 https://www.youtube.com/watch?v=iqu6jGdydxk
	S1E11 https://www.youtube.com/watch?v=xkJwuK_5VxU
	S1E12 https://www.youtube.com/watch?v=kU74UD28stY
	S1E13 https://www.youtube.com/watch?v=3CCpzHduflU
	S1E14 https://www.youtube.com/watch?v=4bY5jrf1WrI
	S1E16 https://www.youtube.com/watch?v=tCRw53mgaQk
	S1E17 https://www.youtube.com/watch?v=Y1YQV2TLgVc
	S1E18 https://www.youtube.com/watch?v=E-1lbQfeqx4
	S1E19 https://www.youtube.com/watch?v=rhashBzUyiU
	S1E20 https://www.youtube.com/watch?v=fO7RVPkFdaQ
	S1E21 https://www.youtube.com/watch?v=InhUva39sjM
	S1E22 https://www.youtube.com/watch?v=vDanKT-UbSE
	S1E23 https://www.youtube.com/watch?v=6LsjwVk5aEc
	S1E24 https://www.youtube.com/watch?v=qxlXXwb_BpQ
	S1E25 https://www.youtube.com/watch?v=crQ801-rrjM
	S1E26 https://www.youtube.com/watch?v=xJJ2kPMkWl0
	
	S2E01 https://youtu.be/0DgYAtk3RXE
	S2E02 https://www.youtube.com/watch?v=MqpWkQuxYYA
	S2E03 https://www.youtube.com/watch?v=JQOJuJYi0DY
	S2E04
	S2E05 https://www.youtube.com/watch?v=m6cwgG-HpiU
	S2E06 https://www.youtube.com/watch?v=yac0kwlhrCA
	S2E07 https://www.youtube.com/watch?v=fnt03VDVO9I
	S2E08 https://www.youtube.com/watch?v=I5wYToRKl_8
	S2E09 https://www.youtube.com/watch?v=XeEkYGMG_dM
	S2E10 https://www.youtube.com/watch?v=Hz_xGYAG3LQ
	S2E11 https://www.youtube.com/watch?v=5OR3PcbWEhY
	S2E12 https://www.youtube.com/watch?v=sjMg7Sbg85Y
	S2E13 https://www.youtube.com/watch?v=NMitgA3t2-k
	S2E14
	S2E15
	S2E16
	S2E17
	S2E18
	S2E19
	S2E20
	S2E21
	S2E22
	S2E23
	S2E24
	S2E25
	S2E26
	S3E01 https://www.youtube.com/watch?v=WH54PNTvW8M
	S3E02 https://www.youtube.com/watch?v=5gSILum380Y
	S3E03 https://www.youtube.com/watch?v=1UWapNe12iI
	S3E04 https://www.youtube.com/watch?v=WoYjCs_9RrI
	S3E05 https://www.youtube.com/watch?v=3ZQZi3uKwOw
	S3E06 https://www.youtube.com/watch?v=I3cLk6ruEg0
	S3E07
	S3E08
	S3E09 https://www.youtube.com/watch?v=PXz58of18nE
	S3E10 https://www.youtube.com/watch?v=kJhgDu-72sU
	S3E11 https://youtu.be/OcINl0dv_V8
	S3E12 https://www.youtube.com/watch?v=SQQbEsiaSu4
	S3E13 https://www.youtube.com/watch?v=7w_MqvAjZyk
	'''
elif "--es" in sys.argv:
	outpath=WORKPATH+"/DL-SPANISH-DUB"
	# https://www.youtube.com/@FriendshipIsMagicEspanol
	targets='''
	S1E01 https://www.youtube.com/watch?v=6aswuKEl2d4
	S1E02 https://www.youtube.com/watch?v=loRcNoCt1Ic
	S1E03 https://www.youtube.com/watch?v=qsWPlSfPlBw
	S1E04 https://www.youtube.com/watch?v=Qrqk0aewuo8
	S1E05 https://www.youtube.com/watch?v=UQjOLSrjlew
	S1E06 https://www.youtube.com/watch?v=pv8xkwErqFQ
	S1E07 https://www.youtube.com/watch?v=Zofm-C9RrFU
	S1E08 https://www.youtube.com/watch?v=Pb33d982Jyk
	S1E09 https://www.youtube.com/watch?v=BzgjT9le9WM
	S1E10 https://www.youtube.com/watch?v=IR7GgY8I8rU
	S1E11 https://www.youtube.com/watch?v=P42lnYIXv_o
	S1E12 https://www.youtube.com/watch?v=e_aB0pU61gI
	S1E13 https://www.youtube.com/watch?v=8KoTKKl4ja4
	S1E14 https://www.youtube.com/watch?v=edi4XTX9ngs
	S1E15 https://www.youtube.com/watch?v=ELjDZ_F5QUE
	S1E16 https://www.youtube.com/watch?v=eAl4TBMVlYI
	S1E17 https://www.youtube.com/watch?v=wmNJSRqJwf8
	S1E18 https://www.youtube.com/watch?v=vjt8hIFxZzg
	S1E19 https://www.youtube.com/watch?v=Mn5pvtN2-us
	S1E20 https://www.youtube.com/watch?v=kgIDtFRHM4g
	S1E21 https://www.youtube.com/watch?v=LibQ3jKAVg4
	S1E22 https://www.youtube.com/watch?v=zfYyFIUYB_I
	S1E23 https://www.youtube.com/watch?v=nhs5nJqocjM
	S1E24 https://www.youtube.com/watch?v=0XP_kfB4xFM
	S1E25 https://www.youtube.com/watch?v=AyLPK2sOIxg
	S1E26 https://www.youtube.com/watch?v=M1Aq_xz9yeE
	S2E01 https://www.youtube.com/watch?v=cnVLW5zDphw
	S2E03 https://www.youtube.com/watch?v=Vk9QB-FVwMQ
	'''
elif "--ru" in sys.argv:
	outpath=WORKPATH+"/DL-RUSSIAN-DUB"
	# https://www.youtube.com/@FriendshipIsMagicRussian
	targets='''
	S1E01 https://youtu.be/KDcdkNM0zh0
	S1E02 https://youtu.be/fibOPedPvQ4
	S1E03 https://youtu.be/xdoNvSqkxuM
	S1E04 https://youtu.be/S1AjANCqLpM
	S1E05 https://youtu.be/3QG5AYivVTY
	S1E06 https://youtu.be/OabjxCulObM
	S1E07 https://youtu.be/dSu1xwwCdIw
	S1E08 https://youtu.be/yCtaToA22bI
	S1E10 https://youtu.be/qF_RwaLHTLc
	S1E11 https://youtu.be/Hn6QVd0Iedo
	S1E12 https://youtu.be/AGyOccZm5k8
	S1E13 https://youtu.be/gt6aL9IQujw
	S1E14 https://youtu.be/csJGgsl1OH8
	S1E15 https://youtu.be/CiDSSp8A9Hs
	S1E16 https://youtu.be/7EMWkX0Z23w
	S1E17 https://youtu.be/farozYB3ezE
	S1E18 https://youtu.be/3MqmFPZkOEE
	S1E19 https://youtu.be/vz33vtu80j0
	S1E20 https://youtu.be/ooMDJQ3GuZs
	S1E21 https://youtu.be/vaPXgxVqigk
	S1E22 https://youtu.be/b96KocDcJO8
	S1E23 https://youtu.be/MH5cqHKNem0
	S1E24 https://youtu.be/T8_79kIBeEE
	S1E25 https://youtu.be/yHYaNdBqr0Q
	S1E26 https://youtu.be/MO7VP0zT9sQ
	'''
elif "--nl" in sys.argv:
	outpath=WORKPATH+"/DL-DUTCH-DUB"
	# https://www.youtube.com/@MyLittlePonyNederlands
	# https://www.youtube.com/@kindertv_nl/playlists
	targets='''
	S1E01 https://youtu.be/jtgoDDkEj1g
	S1E02 https://youtu.be/YI1FPtXKhLY
	S1E03 https://youtu.be/TuFWiAWKVLQ
	S1E04 https://youtu.be/Gdnx2Mvczgc
	S1E05 https://youtu.be/9IdhIC9AcE0
	S1E06 https://youtu.be/9GoWdAhIlJQ
	S1E07 https://youtu.be/GnpGRUNmtT4
	S1E08 https://youtu.be/4WFv_xmtdLE
	S1E09 https://youtu.be/ANiDqRm4wCQ
	S1E10 https://youtu.be/18A3FSberMc
	S1E11 https://youtu.be/oWmzZBjhVgI
	S1E12 https://youtu.be/2BSwUrmNuGY
	S1E13 https://youtu.be/xFHyJu-QHnY
	S1E14 https://youtu.be/AvycGNjZfrI
	S1E15 https://youtu.be/A5x846T4NPc
	S1E16 https://youtu.be/ru0Q5PiL6Is
	S1E17 https://youtu.be/Y-LI5OcGWgs
	S1E18 https://youtu.be/Emq0BuQUJdM
	S1E19 https://youtu.be/EgTGoE0wbzc
	S1E20 https://youtu.be/yQHAe9WSK-Y
	S1E21 https://youtu.be/Ig_l3lOtaSI
	S1E22 https://youtu.be/ulWsYzSCF_k
	S1E23 https://youtu.be/nIRFg9xygh4
	S1E24 https://youtu.be/w1acomC989M
	S1E25 https://youtu.be/WUmbaK1C8Ic
	S1E26 https://youtu.be/w1Lg-n6m-IY
	'''
elif "--fr" in sys.argv:
	outpath=WORKPATH+"/DL-FRENCH-DUB"
	# https://www.youtube.com/@MyLittlePonyFrancaisOfficielle
	targets='''
	S1E01 https://youtu.be/E2trU6P9dUs
	S1E02 https://youtu.be/RUdUlmyF0JE
	S1E03 https://youtu.be/DKj9aI_L-IU
	S1E04 https://youtu.be/p9W-gNeoXnU
	S1E05 https://youtu.be/_5sgB2mi-jM
	S1E06 https://youtu.be/8FQOXIXKxLk
	S1E07 https://youtu.be/wxyPmPHQxAw
	S1E08 https://youtu.be/eR-_pylBAp0
	S1E09 https://youtu.be/cG1dLaYlErg
	S1E10 https://youtu.be/UWsS_TlOR9k
	S1E11 https://youtu.be/bk5ztcSPx8c
	S1E12 https://youtu.be/udcv33XVG_E
	S1E13 https://youtu.be/XUBz-OxHE04
	S1E14 https://youtu.be/etyWRSmPJoE
	S1E15 https://youtu.be/3JHPTfd43ws
	S1E16 https://youtu.be/Rrz-xVktoys
	S1E17 https://youtu.be/Cxz2I2nhIzA
	S1E18 https://youtu.be/BmZYvOOyt4Y
	S1E19 https://youtu.be/SshBdoBfgCY
	S1E20 https://youtu.be/p_bzf7X-G1k
	S1E21 https://youtu.be/0aDpST9DNAE
	S1E22 https://youtu.be/Q1ceI3efw7I
	S1E23 https://youtu.be/7B06RTNjBfs
	S1E24 https://youtu.be/-GthSJTNoK8
	S1E25 https://youtu.be/ifwCPpA8kuo
	S1E26 https://youtu.be/fU6yYopm468
	'''
targets=targets.split("\n")
targets=[i.strip() for i in targets]
targets=[i for i in targets if i]

existing=os.listdir(outpath)

for target in targets:
	ep,url = target.split(" ")
	print(ep)
	exists=False
	for e in existing:
		if e.startswith(ep):
			exists=True
			break
	if exists:
		continue
	
	print("Call yt-dlp")
	subprocess.run([
		"yt-dlp-master",
		"--cookies=/home/chan/Downloads/cookies.firefox-private-YT.txt",
		"-o",outpath+F"/{ep}_%(id)s.%(ext)s",
		"--limit-rate","2.0M",
		url],check=True)
	
	print("Sleep")
	time.sleep(600+random.random()*1200)
	print("About to start!")
	time.sleep(3)
