"""基础测试"""
import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from xhs_hunter.database import Database
from xhs_hunter.models import Account, Topic, Content
from xhs_hunter.topic_generator import TopicGenerator, TOPIC_FORMULAS, CATEGORY_KEYWORDS
from xhs_hunter.copy_generator import CopyGenerator
from xhs_hunter.cover_generator import CoverGenerator, COVER_STYLES
from xhs_hunter.strategy_advisor import StrategyAdvisor, MONETIZATION_STRATEGIES
from xhs_hunter.utils import format_number, parse_number


class TestUtils:
    def test_format_number(self):
        assert format_number(100) == "100"
        assert format_number(1500) == "1.5k"
        assert format_number(15000) == "1.5万"

    def test_parse_number(self):
        assert parse_number("1.2万") == 12000
        assert parse_number("3.4k") == 3400
        assert parse_number("500") == 500


class TestDatabase:
    def setup_method(self):
        self.tmpdir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.tmpdir, "test.db")
        self.db = Database(self.db_path)

    def teardown_method(self):
        self.db.close()

    def test_add_and_get_account(self):
        account = Account(username="test", nickname="测试账号", followers=1000, category="职场搞钱")
        aid = self.db.add_account(account)
        assert aid > 0
        retrieved = self.db.get_account(aid)
        assert retrieved["username"] == "test"
        assert retrieved["followers"] == 1000

    def test_add_topic(self):
        topic = Topic(title="测试选题", category="职场搞钱", formula_type="痛点解决型", potential_score=85.5)
        tid = self.db.add_topic(topic)
        assert tid > 0
        topics = self.db.list_topics()
        assert len(topics) >= 1


class TestTopicGenerator:
    def test_formulas_exist(self):
        assert len(TOPIC_FORMULAS) == 8
        assert "pain_point" in TOPIC_FORMULAS
        assert "list" in TOPIC_FORMULAS

    def test_categories_exist(self):
        assert len(CATEGORY_KEYWORDS) >= 8
        assert "职场搞钱" in CATEGORY_KEYWORDS

    def test_generate_by_category(self):
        tmpdir = tempfile.mkdtemp()
        db = Database(os.path.join(tmpdir, "test.db"))
        gen = TopicGenerator(db)
        topics = gen.generate_by_category("职场搞钱", count=5)
        assert len(topics) == 5
        assert all(t.title for t in topics)
        assert all(0 < t.potential_score <= 100 for t in topics)
        db.close()


class TestCopyGenerator:
    def test_generate(self):
        tmpdir = tempfile.mkdtemp()
        db = Database(os.path.join(tmpdir, "test.db"))
        gen = CopyGenerator(db)
        topic = Topic(title="测试标题", category="职场搞钱", formula_type="痛点解决型",
                      pain_point="加班", solution="效率提升", target_audience="打工人")
        result = gen.generate(topic)
        assert "full_body" in result
        assert "tags" in result
        assert len(result["full_body"]) > 50
        db.close()


class TestCoverGenerator:
    def test_styles_exist(self):
        assert len(COVER_STYLES) == 5

    def test_generate_prompt(self):
        gen = CoverGenerator()
        topic = Topic(title="测试标题测试", category="职场搞钱")
        result = gen.generate_prompt(topic)
        assert "ai_prompt" in result
        assert "design_spec" in result
        assert "main_title" in result
        assert len(result["ai_prompt"]) > 50


class TestStrategyAdvisor:
    def test_stages_exist(self):
        assert len(MONETIZATION_STRATEGIES) == 5

    def test_get_stage_strategy(self):
        tmpdir = tempfile.mkdtemp()
        db = Database(os.path.join(tmpdir, "test.db"))
        advisor = StrategyAdvisor(db)
        stage = advisor.get_stage_strategy(0)
        assert "冷启动期" in stage["name"]
        stage = advisor.get_stage_strategy(10000)
        assert "成熟期" in stage["name"]
        db.close()

    def test_pricing_guide(self):
        tmpdir = tempfile.mkdtemp()
        db = Database(os.path.join(tmpdir, "test.db"))
        advisor = StrategyAdvisor(db)
        pricing = advisor.get_pricing_guide(2000)
        assert "KOC" in pricing["stage"]
        db.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
