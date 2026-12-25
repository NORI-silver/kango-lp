"""写真を整える。長い辺を1600pxまでに縮め、撮影場所などの情報（Exif）を消す。使い方: python3 tools/photo.py 元の写真 photos/<id>/1.jpg（Pillow が必要）"""
import sys,os
from PIL import Image,ImageOps
im=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB');im.thumbnail((1600,1600))
os.makedirs(os.path.dirname(sys.argv[2]) or '.',exist_ok=True)
clean=Image.new('RGB',im.size);clean.paste(im)
for q in(82,74,66,58,50):
    clean.save(sys.argv[2],'JPEG',quality=q,progressive=True)
    if os.path.getsize(sys.argv[2])<=400_000:break
print(sys.argv[2],im.size,os.path.getsize(sys.argv[2]))
