"""Strict reproducibility checks for historical notes; never edit their bytes."""
from pathlib import Path
from PIL import Image
from .core import Blocked, read, sha, inventory
from .workflow import render, check_assets

def pixels(path):
    with Image.open(path) as im:
        return im.size,im.convert("RGBA").tobytes()

def verify_rendered_edition(source,packet,target,c,*,strict_pixels=True):
    """Rebuild using current Skill; browser audit and compare original HTML/pixels.
    Font/browser drift is a refusal, not proof of corruption or permission to rewrite.
    """
    before=inventory(source,ignore_gitkeep=True)
    deck=read(source/"content.json")
    original=check_assets(source)
    rendered=render(deck,packet,target,c)
    if (source/"note.html").read_bytes()!=(target/"note.html").read_bytes():
        raise Blocked("HTML is not reproducible with current Skill; needs revision")
    if len(original)!=len(rendered): raise Blocked("render page count changed")
    fingerprints=set()
    from hashlib import sha256
    for left,right in zip(original,rendered):
        size,data=pixels(left)
        h=sha256(data).hexdigest()
        if h in fingerprints: raise Blocked("duplicate decoded PNG page")
        fingerprints.add(h)
        with Image.open(left) as im:
            if all(lo==hi for lo,hi in im.convert("RGB").getextrema()):
                raise Blocked("uniform/blank PNG page")
        if strict_pixels and (size,data)!=pixels(right):
            raise Blocked("PNG differs from fresh render; inspect font/browser or revise")
    if inventory(source,ignore_gitkeep=True)!=before:
        raise Blocked("source assets changed during verification")
    return {"html":"MATCH","png_pixels":"MATCH" if strict_pixels else "NOT_COMPARED",
            "page_count":len(original),"inventory":before,
            "audit":read(target/"png/manifest.json")["pages"],
            "math":"NOT_RUN","visual":"NOT_RUN"}
