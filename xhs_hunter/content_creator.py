"""内容创建器：一键生成完整内容（选题+文案+封面）"""
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from .database import Database
from .models import Topic, Content
from .topic_generator import TopicGenerator
from .copy_generator import CopyGenerator
from .cover_generator import CoverGenerator
from .utils import slugify, random_id


class ContentCreator:
    """内容创建器：整合选题、文案、封面生成"""

    def __init__(self, db: Database, output_dir: str = None):
        self.db = db
        self.topic_gen = TopicGenerator(db)
        self.copy_gen = CopyGenerator(db)
        self.cover_gen = CoverGenerator(output_dir or "covers")
        self.output_dir = Path(output_dir or "drafts")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def create_from_topic(self, topic: Topic, cover_style: str = None) -> Dict:
        """从选题创建完整内容"""
        # 生成文案
        copy = self.copy_gen.generate(topic)

        # 生成封面
        cover = self.cover_gen.generate_prompt(topic, style=cover_style)

        # 生成标题变体
        title_variants = self.copy_gen.generate_title_variants(topic.title)

        # 保存到数据库
        content = Content(
            topic_id=topic.id,
            title=topic.title,
            body=copy["full_body"],
            tags=copy["tags"].split(),
            cover_prompt=cover["ai_prompt"],
            status="draft",
        )
        content.id = self.db.add_content(content)

        # 生成HTML封面文件
        cover_html_path = self.output_dir / f"cover_{content.id}_{slugify(topic.title)}.html"
        self.cover_gen.generate_html_cover(cover, str(cover_html_path))

        # 生成Markdown草稿文件
        md_path = self.output_dir / f"draft_{content.id}_{slugify(topic.title)}.md"
        self._save_markdown(md_path, topic, copy, cover, title_variants)

        return {
            "content_id": content.id,
            "topic": topic.to_dict(),
            "copy": copy,
            "cover": cover,
            "title_variants": title_variants,
            "files": {
                "markdown": str(md_path),
                "cover_html": str(cover_html_path),
            },
            "status": "draft",
        }

    def create_batch(self, category: str, count: int = 5,
                     account_id: int = None, cover_style: str = None) -> List[Dict]:
        """批量创建内容"""
        # 生成选题
        if account_id:
            topics = self.topic_gen.generate_from_account(account_id, count=count, category=category)
        else:
            topics = self.topic_gen.generate_by_category(category, count=count)

        results = []
        for topic in topics:
            try:
                result = self.create_from_topic(topic, cover_style=cover_style)
                results.append(result)
            except Exception as e:
                results.append({"error": str(e), "topic": topic.title})

        return results

    def create_from_account_analysis(self, account_id: int, count: int = 5,
                                       cover_style: str = None) -> List[Dict]:
        """基于对标账号分析创建内容"""
        from .account_analyzer import AccountAnalyzer
        analyzer = AccountAnalyzer(self.db)
        analysis = analyzer.analyze_account(account_id)

        if "error" in analysis:
            return [{"error": analysis["error"]}]

        category = analysis["account"].get("category", "职场搞钱")
        return self.create_batch(category, count=count, account_id=account_id,
                                  cover_style=cover_style)

    def _save_markdown(self, path: Path, topic: Topic, copy: Dict,
                        cover: Dict, title_variants: List[str]):
        """保存Markdown草稿"""
        md = f"""# {topic.title}

> 选题ID: {topic.id} ｜ 内容ID: 待生成 ｜ 创建时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}
> 赛道: {topic.category} ｜ 公式类型: {topic.formula_type} ｜ 潜力评分: {topic.potential_score}

---

## 📌 标题（5个变体A/B测试）

"""
        for i, v in enumerate(title_variants, 1):
            md += f"{i}. {v}\n"

        md += f"""
---

## ✍️ 正文文案

{copy['full_body']}

---

## 🎨 封面设计

**风格**: {cover['style']}
**主标题**: {cover['main_title']}
**副标题**: {cover['subtitle']}
**背景色**: {cover['bg_color']}
**文字色**: {cover['text_color']}
**强调色**: {cover['accent_color']}

### AI绘图提示词

```
{cover['ai_prompt']}
```

### 设计规范

```json
{json.dumps(cover['design_spec'], ensure_ascii=False, indent=2)}
```

---

## 🏷️ 标签

{copy['tags']}

---

## 📊 发布检查清单

- [ ] 标题包含关键词（前5字埋主词）
- [ ] 正文前100字埋长尾词
- [ ] 封面文字清晰可读
- [ ] 标签5-8个
- [ ] 发布时间：{', '.join(['12:00', '18:00', '21:00'])}
- [ ] 评论区准备3条互动引导

---

*由 xhs-hunter 自动生成*
"""
        with open(path, "w", encoding="utf-8") as f:
            f.write(md)

    def list_drafts(self, status: str = "draft") -> List[Dict]:
        """列出所有草稿"""
        return self.db.list_contents(status=status)

    def mark_ready(self, content_id: int):
        """标记为准备发布"""
        self.db.update_content_status(content_id, "ready")

    def mark_published(self, content_id: int, publish_time: str = None):
        """标记为已发布"""
        if publish_time is None:
            publish_time = datetime.now().isoformat()
        self.db.update_content_status(content_id, "published")
        # 更新发布时间
        content = self.db.get_content(content_id)
        if content:
            data = content.get("platform_data", {})
            data["publish_time"] = publish_time
            self.db.update_content_platform_data(content_id, data)
