"""Actual Chromium reproduction smoke, isolated temp assets; no model or human review."""
import sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import core
from scripts.workflow import render
from scripts.verify_assets import verify_rendered_edition

def main():
    c=core.config()
    packet=core.plan(c,topic="PRI-G02-S1-C06-001")[0]
    # Use an actual repository deck; render all six from source independently.
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        for ep in core.edition_packets(packet):
            deck=core.read(core.guard_dest(ep)/"content.json")
            src=root/"first"/ep["variant"]
            render(deck,ep,src,c)
            checked=verify_rendered_edition(src,ep,root/"second"/ep["variant"],c)
            assert checked["html"]=="MATCH" and checked["png_pixels"]=="MATCH"
            print(ep["variant"],"actual HTML / decoded PNG reproduction MATCH",checked["page_count"],flush=True)
    print("Browser recovery fixture PASS; independent math/visual/human review NOT_RUN")
if __name__=="__main__": main()
