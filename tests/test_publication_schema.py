import copy
import json
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import validate_schema


class PublicationSchemaTests(unittest.TestCase):
    def record(self):
        return {
            "schema_version":1,"topic_id":"PRI-G01-S1-C01-001",
            "variant":"xhs-zh-cn","title":"数一数","platform":"xiaohongshu",
            "language":"zh-CN","status":"reviewing",
            "review":{"math":"pending","visual":"pending","evidence":"review.md"},
        }

    def errors(self,record):
        validator=getattr(validate_schema,"publication_errors",None)
        if validator is None:self.fail("shared publication_errors validator is missing")
        return validator(record)

    def test_valid_reviewing_and_published_records(self):
        self.assertEqual(self.errors(self.record()),[])
        published=self.record();published.update(status="published",published_at="2026-12-04",skill_version="4.0.0")
        published["review"]={"math":"pass","visual":"pass","evidence":"review.md"}
        self.assertEqual(self.errors(published),[])

    def test_draft_still_requires_review_evidence_fields(self):
        record=self.record();record["status"]="draft";record.pop("review")
        self.assertTrue(self.errors(record))

    def test_published_requires_date_and_skill_version(self):
        for field in ("published_at","skill_version"):
            with self.subTest(field=field):
                record=self.record();record.update(status="published",published_at="2026-12-04",skill_version="4.0.0")
                record["review"]={"math":"pass","visual":"pass","evidence":"review.md"}
                record.pop(field)
                self.assertTrue(self.errors(record))

    def test_published_requires_human_review_passes(self):
        record=self.record();record.update(status="published",published_at="2026-12-04",skill_version="4.0.0")
        self.assertTrue(self.errors(record))

    def test_invalid_publication_date_is_rejected(self):
        record=self.record();record.update(status="published",published_at="not-a-date",skill_version="4.0.0")
        record["review"]={"math":"pass","visual":"pass","evidence":"review.md"}
        self.assertTrue(self.errors(record))

    def test_all_committed_publications_satisfy_schema(self):
        paths=list((ROOT/"notes").rglob("publication.json"))
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(self.errors(json.loads(path.read_text(encoding="utf-8"))),[])


if __name__=="__main__":unittest.main()
