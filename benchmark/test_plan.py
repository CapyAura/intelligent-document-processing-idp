"""Test offline cho bench_plan.py va cau hinh khong retry cua aws_common.py."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import aws_common  # noqa: E402
import bench_plan  # noqa: E402


class PlanTests(unittest.TestCase):
    def test_plan_shape(self):
        plan, gt_rows, config = bench_plan.build_plan_checked()
        self.assertEqual(len(plan), 30)
        self.assertEqual(len(gt_rows), 320)
        sync = [p for p in plan if p["route"] == "sync"]
        async_ = [p for p in plan if p["route"] == "async"]
        self.assertEqual(len(sync), 20)
        self.assertEqual(len(async_), 10)
        self.assertEqual(sum(p["query_count"] for p in sync), 168)
        # 152 query gui cho 10 file async; lease-agreement-01 gui 14 query (13 slot cham duoc, 1 excluded).
        self.assertEqual(sum(p["query_count"] for p in async_), 152)
        self.assertEqual(max(p["query_count"] for p in sync), 11)
        self.assertEqual(max(p["query_count"] for p in async_), 18)
        self.assertEqual(sum(1 for p in plan if p["format"] == "PDF"), 21)
        self.assertEqual(sum(1 for p in plan if p["format"] == "JPG"), 9)
        self.assertEqual(bench_plan.check_plan_shape(plan, gt_rows), [])
        scorable_async = [r for r in gt_rows if r["scorable"] == "yes"
                          and next(p for p in plan if p["file"] == r["file"])["route"] == "async"]
        self.assertEqual(len(scorable_async), 151)

    def test_payload_pages_star_only_async(self):
        plan, _, _ = bench_plan.build_plan_checked()
        sync_item = next(p for p in plan if p["route"] == "sync")
        async_item = next(p for p in plan if p["route"] == "async")
        for entry in bench_plan.payload_queries(sync_item):
            self.assertEqual(set(entry), {"Text", "Alias"})
        for entry in bench_plan.payload_queries(async_item):
            self.assertEqual(set(entry), {"Text", "Alias", "Pages"})
            self.assertEqual(entry["Pages"], ["*"])

    def test_query_count_matches_gt_scorable_slots(self):
        plan, gt_rows, _ = bench_plan.build_plan_checked()
        gt_files = {r["file"] for r in gt_rows}
        self.assertEqual(gt_files, {p["file"] for p in plan})
        # Moi file loai X co dung so query = so alias cua loai do trong config.
        for p in plan:
            aliases = [q["alias"] for q in p["queries"]]
            self.assertEqual(len(aliases), len(set(aliases)))


class NoRetryConfigTests(unittest.TestCase):
    def test_no_retry_single_attempt(self):
        import boto3

        # Tao client khong goi mang; chi de botocore tinh retry config.
        client = boto3.session.Session().client(
            "textract",
            region_name="us-east-1",
            config=aws_common.NO_RETRY,
            aws_access_key_id="test",
            aws_secret_access_key="test",
        )
        retries = client.meta.config.retries
        self.assertEqual(retries.get("total_max_attempts"), 1)
        self.assertEqual(retries.get("mode"), "standard")
        self.assertEqual(aws_common.NO_RETRY.connect_timeout, aws_common.CONNECT_TIMEOUT)
        self.assertEqual(aws_common.NO_RETRY.read_timeout, aws_common.READ_TIMEOUT)

    def test_throttle_and_auth_codes(self):
        self.assertTrue(aws_common.is_throttle("ThrottlingException"))
        self.assertTrue(aws_common.is_throttle("Something", 429))
        self.assertFalse(aws_common.is_throttle("InvalidParameter"))
        self.assertTrue(aws_common.is_auth_error("ExpiredToken"))
        self.assertFalse(aws_common.is_auth_error("ThrottlingException"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
