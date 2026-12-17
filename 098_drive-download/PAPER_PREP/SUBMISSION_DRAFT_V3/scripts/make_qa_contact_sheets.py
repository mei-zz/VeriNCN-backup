import glob,os,math
from PIL import Image,ImageOps,ImageDraw
base=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for folder,name in [("qa/rendered_docx_release_final_v3","docx_contact_release_final_v3"),("qa/rendered_pdf_release_final_v3","latex_contact_release_final_v3")]:
    files=sorted(glob.glob(os.path.join(base,folder,"page-*.png")))
    thumbs=[]
    for path in files:
        im=Image.open(path).convert("RGB")
        im.thumbnail((255,330))
        tile=Image.new("RGB",(275,365),"white")
        tile.paste(im,((275-im.width)//2,22))
        d=ImageDraw.Draw(tile); d.text((8,5),os.path.basename(path),fill="black")
        thumbs.append(tile)
    cols=4; rows=(len(thumbs)+cols-1)//cols
    sheet=Image.new("RGB",(cols*275,rows*365),(225,225,225))
    for i,im in enumerate(thumbs): sheet.paste(im,((i%cols)*275,(i//cols)*365))
    out=os.path.join(base,"qa",name+".jpg")
    sheet.save(out,quality=88)
    print(out,len(files))
