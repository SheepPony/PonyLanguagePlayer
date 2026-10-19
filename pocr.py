from paddleocr import PaddleOCR
import numpy
import PIL.Image

ocr = PaddleOCR(
	use_doc_orientation_classify=False, 
	use_doc_unwarping=False, 
	use_textline_orientation=False,
	lang="ch",
	ocr_version="PP-OCRv6",
	text_detection_model_name="PP-OCRv6_tiny_det",
	text_recognition_model_name="PP-OCRv6_tiny_rec",
	engine="paddle",
	device="cpu",
	text_rec_score_thresh=0.8
)

def recognize(pimg):
	pr = ocr.predict(numpy.array(pimg))
	lines=[]
	for r in pr:  
		lines.append(" ".join(r["rec_texts"]))
	return " ".join(lines)
    
#res.save_to_img("output")  
    
#res.save_to_json("output")  
#r=recognize(PIL.Image.open("./vlcsnap-2026-10-19-22h52m47s034.png"))
#print(r)
recognize(PIL.Image.new("RGB",[100,100]))

if __name__=="__main__":
	pr = ocr.predict(
		numpy.array(
			PIL.Image.open("./vlcsnap-2026-10-19-22h52m47s034.png")))
	print(pr)
