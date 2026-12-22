"""Mutation tests for the full 1,585-item source and work-package registry."""
import copy, json, tempfile, unittest
from pathlib import Path
from validate_full_cycle_registry import CatalogueError, validate

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"SOURCE_ITEMS_001_1585.md"
REGISTRY=HERE/"full_cycle_registry_1585.json"

class FullCycleRegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.source=Path(self.tmp.name)/"source.md"
        self.registry=Path(self.tmp.name)/"registry.json"
        self.source.write_bytes(SOURCE.read_bytes())
        self.data=json.loads(REGISTRY.read_text(encoding="utf-8"))
    def tearDown(self): self.tmp.cleanup()
    def write(self,data=None):
        self.registry.write_text(json.dumps(data or self.data,ensure_ascii=False),encoding="utf-8")
    def test_full_source_and_parallel_work_packages_pass(self):
        self.write(); result=validate(self.source,self.registry)
        self.assertEqual((result["source_items"],result["stages"],result["cross_cutting_systems"],result["work_packages"]),(1585,71,25,17))
    def test_missing_source_item_fails(self):
        text=self.source.read_text(encoding="utf-8").replace("1585. Production Reporting","")
        self.source.write_text(text,encoding="utf-8"); self.write()
        with self.assertRaises(CatalogueError): validate(self.source,self.registry)
    def test_title_drift_fails(self):
        d=copy.deepcopy(self.data); d["item_registry"][0][1]="Invented title"; self.write(d)
        with self.assertRaisesRegex(CatalogueError,"title differs"): validate(self.source,self.registry)
    def test_stage_gap_fails(self):
        d=copy.deepcopy(self.data); d["stage_ranges"][0]["last"]=29; self.write(d)
        with self.assertRaises(CatalogueError): validate(self.source,self.registry)
    def test_stage_double_ownership_fails(self):
        d=copy.deepcopy(self.data); d["work_packages"][1]["stages"].append(1); self.write(d)
        with self.assertRaises(CatalogueError): validate(self.source,self.registry)
    def test_cross_cutting_owner_is_mandatory(self):
        d=copy.deepcopy(self.data); d["work_packages"]=[p for p in d["work_packages"] if p["id"]!="WP17"]; self.write(d)
        with self.assertRaisesRegex(CatalogueError,"WP17"): validate(self.source,self.registry)
    def test_source_stage_ids_must_be_contiguous(self):
        text=self.source.read_text(encoding="utf-8").replace("### Этап 71.","### Этап 72.",1)
        self.source.write_text(text,encoding="utf-8"); self.write()
        with self.assertRaisesRegex(CatalogueError,"stage IDs must be exactly 1..71"): validate(self.source,self.registry)

    def test_item_must_fall_inside_declared_source_stage_range(self):
        text=self.source.read_text(encoding="utf-8").replace("пункты 1–30)","пункты 1–29)",1)
        self.source.write_text(text,encoding="utf-8"); self.write()
        with self.assertRaisesRegex(CatalogueError,"falls outside declared stage"): validate(self.source,self.registry)

    def test_work_package_stage_list_must_match_its_ranges(self):
        d=copy.deepcopy(self.data); d["work_packages"][0]["stages"].append(7); self.write(d)
        with self.assertRaisesRegex(CatalogueError,"stage list and range ownership differ"): validate(self.source,self.registry)

    def test_unhashable_status_is_a_catalogue_error_not_a_type_error(self):
        d=copy.deepcopy(self.data); d["item_registry"][0][4]=["PASS"]; self.write(d)
        with self.assertRaises(CatalogueError): validate(self.source,self.registry)

    def test_unhashable_work_package_range_stage_fails_closed(self):
        d=copy.deepcopy(self.data); d["work_packages"][0]["ranges"][0]["stage"]=[1]; self.write(d)
        with self.assertRaises(CatalogueError): validate(self.source,self.registry)

    def test_global_owner_requires_positive_issue_number(self):
        d=copy.deepcopy(self.data); d["global_owners"][0]["issue"]=0; self.write(d)
        with self.assertRaisesRegex(CatalogueError,"positive issue number"): validate(self.source,self.registry)

    def test_registry_root_must_be_an_object(self):
        self.registry.write_text("[]",encoding="utf-8")
        with self.assertRaisesRegex(CatalogueError,"root must be an object"): validate(self.source,self.registry)

    def test_registry_item_omission_fails(self):
        d=copy.deepcopy(self.data); d["item_registry"].pop(); self.write(d)
        with self.assertRaises(CatalogueError): validate(self.source,self.registry)


    def test_qa_independence_is_not_claimed_without_independent_evidence(self):
        self.write()
        result=validate(self.source,self.registry)
        self.assertEqual(result["status"],"PASS")
        qa=next(x for x in self.data["global_owners"] if x["id"]=="QA")
        self.assertEqual(qa["independence_status"],"NOT_ESTABLISHED")
        self.assertFalse(qa["independence_claim_permitted"])

    def test_qa_separation_controls_cannot_be_removed(self):
        data=copy.deepcopy(self.data)
        qa=next(x for x in data["global_owners"] if x["id"]=="QA")
        qa["separation_requirements"]=[]
        self.write(data)
        with self.assertRaisesRegex(CatalogueError,"QA separation requirements are incomplete"):
            validate(self.source,self.registry)

    def test_qa_independence_cannot_be_self_declared(self):
        data=copy.deepcopy(self.data)
        qa=next(x for x in data["global_owners"] if x["id"]=="QA")
        qa["independence_status"]="ESTABLISHED"
        qa["independence_claim_permitted"]=True
        self.write(data)
        with self.assertRaisesRegex(CatalogueError,"NOT_ESTABLISHED"):
            validate(self.source,self.registry)

if __name__=="__main__": unittest.main()
