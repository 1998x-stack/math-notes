"""Explicit, locked recovery operations. Never overwrite note assets or invent review evidence."""
from __future__ import annotations

import json
import re
import time
import uuid
from pathlib import Path

from .core import (STATE, ROOT, Blocked, atomic_json, canonical, digest, edition_packets,
                   guard_dest, inventory, read)
from .bundle import derive, validate_bundle
from .workflow import check_assets, check_platform_bodies, validate_deck
from .sync import _seal_matches
from . import recovery_journal, checkpoint_migration


def _packet_identity(packet):
    key=packet.get("key")
    fp=packet.get("fingerprint")
    if (not isinstance(key,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*",key)
            or not isinstance(fp,str) or not re.fullmatch(r"[0-9a-f]{64}",fp)
            or packet.get("topic_id")!=key or packet.get("topic",{}).get("id")!=key
            or digest({k:v for k,v in packet.items() if k!="fingerprint"})!=fp):
        raise Blocked("invalid recovery packet identity")
    return key,fp


def _row_packet(row, current):
    old=json.loads(row["packet"])
    key,fp=_packet_identity(old)
    if key!=row["key"] or fp!=row["fingerprint"] or key!=current["key"]:
        raise Blocked("queue packet mismatch")
    # Only runner/Skill fingerprint drift is eligible for this explicit migration.
    # Source, routing, runtime, prerequisite and destination changes need separate review.
    if not checkpoint_migration.compatible(old,current):
        raise Blocked("source, routing, runtime or destinations changed; inspect before recovery")
    return old


def _empty(packet):
    for ep in edition_packets(packet):
        if any(p.name!=".gitkeep" for p in guard_dest(ep).iterdir()):
            raise Blocked("existing edition; recovery must never overwrite")


def _work(packet):
    key,fp=_packet_identity(packet)
    path=STATE/"work"/key/fp
    for p in (STATE,STATE/"work",path.parent,path):
        if p.is_symlink():
            raise Blocked("symlink in work path")
    return path


def _archive_snapshot(row, checkpoint, reason):
    target=STATE/"archive"/"recovery"/(row["key"]+"-"+uuid.uuid4().hex)
    target.mkdir(parents=True,exist_ok=False)
    atomic_json(target/"job.json",dict(row))
    if checkpoint is not None:
        atomic_json(target/"checkpoint.json",checkpoint)
    atomic_json(target/"note.json",{"reason":reason,"at":time.time()})
    return target


def resume_exhausted(conn,row,current,c,candidate_path=None):
    """Renew an explicit budget once per invocation, carrying only untrusted drafts.

    Caller holds controller_lock. Old fingerprint work, logs and reviews stay intact.
    New fingerprint never imports review/render caches or runtime identity.
    """
    key,fp=_packet_identity(current)
    pending=recovery_journal.pending(STATE,key)
    if pending is not None:
        if pending["packet"]!=current: raise Blocked("pending recovery uses another packet")
        return recovery_journal.apply(conn,STATE,pending)
    if row["status"]!="BLOCKED" or "repair budget exhausted" not in (row["error"] or ""):
        raise Blocked("only repair-budget BLOCKED jobs qualify")
    old=_row_packet(row,current)
    _empty(old); _empty(current)
    source=_work(old); target=_work(current)
    if (source/"seal.json").exists() or (target/"seal.json").exists():
        raise Blocked("sealed work must use normal promotion recovery")
    cp=source/"checkpoint.json"
    if cp.is_symlink() or not cp.is_file():
        raise Blocked("missing or unsafe checkpoint")
    before=read(cp)
    if (not isinstance(before,dict) or type(before.get("round")) is not int
            or (before["round"]<=c["repair_rounds"] and before.get("stop_reason") not in {"repeated_candidate","stagnant_issues"}) or before.get("candidate") is not None):
        raise Blocked("checkpoint does not show an exhausted repair budget")
    previous=before.get("previous")
    if previous is None and candidate_path is None:
        raise Blocked("no recoverable bilingual draft; provide --candidate or explicitly restart")
    if previous is not None and (not isinstance(previous,dict) or set(previous)!={"zh-CN","en"}):
        raise Blocked("invalid previous bilingual draft")
    feedback=before.get("feedback")
    if not isinstance(feedback,dict):
        raise Blocked("missing repair feedback")
    candidate=None
    if candidate_path is not None:
        candidate=read(candidate_path)
        validate_bundle(candidate,current)
    state=checkpoint_migration.checkpoint_state(before,renew=True,candidate=candidate)
    # Do not overwrite any existing new-fingerprint work, except an exact checkpoint
    # left by an interrupted identical recovery before the database transition.
    if target!=source and target.exists():
        if ({p.name for p in target.iterdir()}!={"checkpoint.json"}
                or (target/"checkpoint.json").is_symlink()
                or read(target/"checkpoint.json")!=state):
            raise Blocked("new fingerprint work already exists; inspect first")
    saved=_archive_snapshot(row,before,"explicit repair budget renewal; original work retained")
    target_before=read(target/"checkpoint.json") if (target/"checkpoint.json").exists() else None
    return recovery_journal.begin(conn,STATE,row,current,state,target_before,saved,before["round"])



def inspect_existing(packet,c):
    """Read-only asset checks; no seal, editorial status or queue changes."""
    key,fp=_packet_identity(packet)
    editions=edition_packets(packet)
    reports=[]; decks={}; paths={}
    required={"content.json","note.html","review.md","publication.json","png/manifest.json"}
    import jsonschema
    schema=jsonschema.Draft202012Validator(read(ROOT/"schemas/publication.schema.json"),
                                            format_checker=jsonschema.FormatChecker())
    for ep in editions:
        v=ep["variant"]
        result={"variant":v,"status":"unverified"}
        try:
            dest=guard_dest(ep)
            inv=inventory(dest,ignore_gitkeep=True)
            if not required<=inv.keys():
                raise Blocked("missing required assets: "+",".join(sorted(required-inv.keys())))
            deck=validate_deck(read(dest/"content.json"),ep)
            pub=read(dest/"publication.json"); schema.validate(pub)
            if (pub["topic_id"]!=key or pub["variant"]!=v
                    or pub["language"]!=ep["routing"]["language"]
                    or pub["platform"]!=ep["routing"]["platform"]
                    or pub["title"] not in (deck["title"],packet["topic"].get("title"),packet["topic"].get("title_en")) or pub.get("review",{}).get("evidence")!="review.md"
                    or not (dest/"review.md").read_text(encoding="utf-8").strip()
                    or not (dest/"note.html").stat().st_size):
                raise Blocked("publication or evidence mismatch")
            if pub["status"]=="published" and (pub["review"].get("math")!="pass"
                    or pub["review"].get("visual")!="pass" or not pub.get("skill_version")
                    or not pub.get("published_at")):
                raise Blocked("published without required fields")
            pages=check_assets(dest)
            manifest=read(dest/"png/manifest.json")
            if manifest["scale"]!=c["scale"]:
                raise Blocked("export scale differs from configured scale")
            result.update(status="asset_checks_pass",pages=len(pages),
                          publication=pub["status"],inventory=inv)
            decks[v]=deck; paths[v]=dest
        except (Blocked,ValueError,KeyError,TypeError,OSError,jsonschema.ValidationError) as e:
            result.update(status="needs_inspection",reason=str(e)[:400])
        reports.append(result)
    parity=False; reason=None
    if len(decks)==6:
        try:
            base={ep["routing"]["language"]:decks[ep["variant"]] for ep in editions
                  if ep["routing"]["platform"]=="xiaohongshu"}
            if derive(base,packet)!=decks:
                raise Blocked("same-language editions differ outside platform")
            from .workflow import body_html_signature
            for lang in ("zh-CN","en"):
                signatures={body_html_signature(paths[ep["variant"]],decks[ep["variant"]])
                            for ep in editions if ep["routing"]["language"]==lang}
                if len(signatures)!=1:
                    raise Blocked("same-language HTML differs outside platform")
            parity=True
        except (Blocked,ValueError,KeyError,TypeError,OSError,jsonschema.ValidationError) as e:
            reason=str(e)[:400]
    return {"ok":parity,"topic_id":key,"fingerprint":fp,"editions":reports,
            "structural_parity":parity,"parity_error":reason,
            "math_semantics":"NOT_RUN","visual_review":"NOT_RUN",
            "seal":"NOT_CHECKED","note":"Asset checks are not evidence of independent math or visual review."}


def recover_known_seal(conn,current,c):
    """Recover a BLOCKED row ONLY from its original, matching production seal.

    A missing seal cannot be manufactured from current files. Historical assets
    without a trusted seal remain protected pending separately evidenced adoption.
    """
    key,fp=_packet_identity(current)
    row=conn.execute("SELECT * FROM jobs WHERE key=?",(key,)).fetchone()
    if not row or row["status"]!="BLOCKED":
        raise Blocked("only existing BLOCKED rows qualify")
    row=dict(row); old=_row_packet(row,current)
    work=_work(old); seal=work/"seal.json"
    if seal.is_symlink() or not seal.is_file():
        raise Blocked("original seal absent; inspect-existing only; no automatic adoption")
    ok,reason=_seal_matches(old,seal)
    if not ok:
        raise Blocked("original seal mismatch: "+reason)
    checked=inspect_existing(current,c)
    if not checked["ok"]:
        raise Blocked("existing asset checks failed; inspect-existing for details")
    # Compare the ready inventory as well; a raw hash list without the original
    # generation/review artifacts is not enough to establish promotion provenance.
    original=read(seal)
    if any(inventory(work/"ready"/ep["variant"])!=original[ep["variant"]]
           for ep in edition_packets(old)):
        raise Blocked("original sealed ready inventory mismatch")
    _archive_snapshot(row,None,"recover original matching production seal")
    # Preserve the original packet/fingerprint: verify uses that exact seal.
    # Do not infer formal editorial approval, and do not upgrade visual status.
    status="MANUAL_REVIEW"
    with conn:
        cur=conn.execute("UPDATE jobs SET status=?,error=NULL,updated=? "
                         "WHERE key=? AND fingerprint=? AND status='BLOCKED'",
                         (status,time.time(),key,row["fingerprint"]))
        if cur.rowcount!=1:
            raise Blocked("queue changed during recovery")
    return {"ok":True,"topic_id":key,"status":status,"fingerprint":row["fingerprint"],
            "seal":"MATCH","publication_unchanged":True,"fresh_math_review":"NOT_RUN",
            "fresh_visual_review":"NOT_RUN"}
