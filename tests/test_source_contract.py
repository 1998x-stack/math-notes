import copy
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import catalog


class SourceContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=catalog.load()
        cls.row=next(copy.deepcopy(r) for r in cls.rows if r["source"]["commit"] is not None)

    def validate(self,row):
        validator=getattr(catalog,"validate_source",None)
        if validator is None:self.fail("catalog.validate_source is missing")
        validator(row)

    def test_mutable_or_mismatched_github_urls_are_rejected(self):
        source=self.row["source"]
        urls={
            "mutable_branch":f'https://github.com/{source["repo"]}/blob/main/{source["path"]}',
            "wrong_commit":f'https://github.com/{source["repo"]}/blob/{"0"*40}/{source["path"]}',
            "wrong_path":f'https://github.com/{source["repo"]}/blob/{source["commit"]}/files/other.json',
            "wrong_repo":f'https://github.com/example/other/blob/{source["commit"]}/{source["path"]}',
        }
        for name,url in urls.items():
            with self.subTest(name=name):
                row=copy.deepcopy(self.row);row["source"]["url"]=url
                with self.assertRaises(ValueError):self.validate(row)

    def test_all_current_sources_satisfy_the_exact_contract(self):
        for row in self.rows:
            with self.subTest(topic=row["id"]):
                self.validate(row)


if __name__=="__main__":unittest.main()
