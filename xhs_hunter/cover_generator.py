"""封面生成器：生成小红书封面提示词和设计规范"""
import random
from typing import List, Dict, Optional
from pathlib import Path
from .models import Topic


# 小红书封面风格模板
COVER_STYLES = {
    "minimalist": {
        "name": "极简风",
        "description": "干净背景+大字标题，高级感强",
        "bg_colors": ["#FFFFFF", "#F5F5F7", "#FAFAFA", "#FFF5F5"],
        "text_colors": ["#1A1B1C", "#333333", "#FF2442"],
        "font_style": "bold sans-serif",
        "layout": "center",
    },
    "magazine": {
        "name": "杂志风",
        "description": "图文排版，像杂志封面一样有质感",
        "bg_colors": ["#FFF8F0", "#F0F7FF", "#F5F0FF", "#FFFAF0"],
        "text_colors": ["#2D2D2D", "#1A1B1C", "#B8860B"],
        "font_style": "serif + sans-serif mix",
        "layout": "left_text_right_image",
    },
    "cute": {
        "name": "可爱风",
        "description": "手绘元素+明亮色彩，适合女性向内容",
        "bg_colors": ["#FFE4E8", "#E8F4FF", "#FFF4E0", "#F0FFE4"],
        "text_colors": ["#FF6B8A", "#4A90D9", "#FF9F43", "#54A24B"],
        "font_style": "rounded bold",
        "layout": "scattered",
    },
    "professional": {
        "name": "专业风",
        "description": "深色背景+金色/白色文字，适合职场/搞钱内容",
        "bg_colors": ["#1A1B2E", "#2D2D3F", "#0F0F1A", "#1E1E2E"],
        "text_colors": ["#FFD700", "#FFFFFF", "#FFD700"],
        "font_style": "bold modern sans-serif",
        "layout": "center_with_accent",
    },
    "lifestyle": {
        "name": "生活风",
        "description": "实拍图+文字叠加，真实感强",
        "bg_colors": ["#FDF6F0", "#F0F7F4", "#F5F0EB", "#EBF0F5"],
        "text_colors": ["#5D4E37", "#3D5A4E", "#4A4A4A"],
        "font_style": "handwritten + print mix",
        "layout": "bottom_text",
    },
}


# 封面文字排版策略
COVER_LAYOUTS = {
    "center": "标题居中，上下留白，副标题在主标题下方",
    "left_text_right_image": "左侧文字，右侧配图/插画，文字左对齐",
    "top_title_bottom_content": "顶部大标题，底部内容摘要",
    "bottom_text": "图片占满，文字在底部半透明遮罩上",
    "scattered": "文字和装饰元素散点分布，活泼有动感",
    "center_with_accent": "标题居中，两侧有装饰线条或元素",
}


class CoverGenerator:
    """封面生成器"""

    def __init__(self, output_dir: str = "covers"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_prompt(self, topic: Topic, style: str = None) -> Dict:
        """生成封面AI绘图提示词"""
        style_key = style or self._recommend_style(topic.category)
        style_config = COVER_STYLES.get(style_key, COVER_STYLES["minimalist"])

        bg_color = random.choice(style_config["bg_colors"])
        text_color = random.choice(style_config["text_colors"])
        accent_color = self._get_accent_color(text_color)

        # 生成主标题（截断到适合封面的长度）
        main_title = self._truncate_for_cover(topic.title, 12)
        subtitle = self._generate_subtitle(topic)

        # 构建提示词
        prompt = self._build_prompt(
            main_title=main_title,
            subtitle=subtitle,
            style_config=style_config,
            bg_color=bg_color,
            text_color=text_color,
            accent_color=accent_color,
            category=topic.category or "职场搞钱",
        )

        # 生成HTML/CSS设计规范（可用于手动制作）
        design_spec = self._generate_design_spec(
            topic=topic,
            style_config=style_config,
            bg_color=bg_color,
            text_color=text_color,
            accent_color=accent_color,
            main_title=main_title,
            subtitle=subtitle,
        )

        return {
            "style": style_config["name"],
            "main_title": main_title,
            "subtitle": subtitle,
            "bg_color": bg_color,
            "text_color": text_color,
            "accent_color": accent_color,
            "ai_prompt": prompt,
            "design_spec": design_spec,
            "layout": style_config["layout"],
        }

    def _recommend_style(self, category: str) -> str:
        """根据赛道推荐封面风格"""
        style_map = {
            "职场搞钱": "professional",
            "美妆护肤": "minimalist",
            "穿搭": "magazine",
            "母婴育儿": "cute",
            "家居好物": "lifestyle",
            "美食": "lifestyle",
            "AI工具": "professional",
            "个人成长": "minimalist",
        }
        return style_map.get(category, "minimalist")

    def _truncate_for_cover(self, text: str, max_len: int = 12) -> str:
        """截断标题以适应封面"""
        if len(text) <= max_len:
            return text
        # 尝试在标点处截断
        for sep in ["！", "？", "，", "。", "|", "｜", " "]:
            if sep in text:
                parts = text.split(sep)
                if len(parts[0]) <= max_len + 2:
                    return parts[0] + "…"
        return text[:max_len] + "…"

    def _generate_subtitle(self, topic: Topic) -> str:
        """生成副标题"""
        templates = [
            f"{topic.target_audience or '所有人'}必看",
            f"亲测有效｜建议收藏",
            f"{topic.pain_point or '干货'}分享",
            "看完就会｜建议收藏",
            "手把手教你｜超详细",
        ]
        return random.choice(templates)

    def _get_accent_color(self, text_color: str) -> str:
        """获取强调色"""
        accent_map = {
            "#FF2442": "#FFD700",
            "#1A1B1C": "#FF2442",
            "#FFD700": "#FFFFFF",
            "#FFFFFF": "#FFD700",
            "#333333": "#FF2442",
        }
        return accent_map.get(text_color, "#FF2442")

    def _build_prompt(self, main_title: str, subtitle: str, style_config: Dict,
                       bg_color: str, text_color: str, accent_color: str,
                       category: str) -> str:
        """构建AI绘图提示词"""
        style_name = style_config["name"]

        prompt_parts = [
            f"小红书封面设计，{style_name}风格，竖版3:4比例",
            f"背景颜色{bg_color}，干净简洁",
            f"主标题文字：\"{main_title}\"，大号粗体{style_config['font_style']}，颜色{text_color}",
            f"副标题文字：\"{subtitle}\"，较小字号，颜色{accent_color}",
            f"排版方式：{COVER_LAYOUTS.get(style_config['layout'], '居中')}",
            f"主题：{category}内容封面",
            "高分辨率，专业设计，社交媒体风格，文字清晰可读",
        ]

        # 根据风格添加额外元素
        if style_name == "可爱风":
            prompt_parts.append("添加手绘装饰元素，如星星、爱心、波浪线，明亮活泼")
        elif style_name == "专业风":
            prompt_parts.append("添加几何线条装饰，高级感，商务风格")
        elif style_name == "杂志风":
            prompt_parts.append("杂志排版风格，有条形码元素，高级质感")
        elif style_name == "生活风":
            prompt_parts.append("温暖治愈的氛围，柔和光影，生活气息")

        return "，".join(prompt_parts)

    def _generate_design_spec(self, topic: Topic, style_config: Dict,
                                bg_color: str, text_color: str, accent_color: str,
                                main_title: str, subtitle: str) -> Dict:
        """生成HTML/CSS设计规范（可直接用于制作封面）"""
        return {
            "canvas": {"width": 1080, "height": 1440, "ratio": "3:4"},
            "background": bg_color,
            "title": {
                "text": main_title,
                "font_size": 96,
                "font_weight": "bold",
                "color": text_color,
                "font_family": style_config["font_style"],
                "position": "center" if style_config["layout"] == "center" else "top",
            },
            "subtitle": {
                "text": subtitle,
                "font_size": 40,
                "font_weight": "normal",
                "color": accent_color,
                "position": "below_title",
            },
            "accent": {
                "color": accent_color,
                "elements": ["underline", "side_bar", "corner_decoration"],
            },
            "padding": {"top": 120, "bottom": 120, "left": 80, "right": 80},
        }

    def generate_html_cover(self, cover_data: Dict, output_path: str = None) -> str:
        """生成HTML格式的封面（可截图使用）"""
        spec = cover_data["design_spec"]
        title = spec["title"]
        subtitle = spec["subtitle"]

        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  body {{
    margin: 0;
    padding: 0;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    background: #eee;
  }}
  .cover {{
    width: {spec['canvas']['width']}px;
    height: {spec['canvas']['height']}px;
    background: {spec['background']};
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    padding: {spec['padding']['top']}px {spec['padding']['left']}px;
    box-sizing: border-box;
    overflow: hidden;
  }}
  .accent-bar {{
    position: absolute;
    top: 80px;
    left: 50%;
    transform: translateX(-50%);
    width: 120px;
    height: 8px;
    background: {spec['accent']['color']};
    border-radius: 4px;
  }}
  .title {{
    font-size: {title['font_size']}px;
    font-weight: {title['font_weight']};
    color: {title['color']};
    text-align: center;
    line-height: 1.3;
    margin-bottom: 40px;
    max-width: 900px;
    word-break: break-all;
  }}
  .subtitle {{
    font-size: {subtitle['font_size']}px;
    color: {subtitle['color']};
    text-align: center;
    letter-spacing: 4px;
  }}
  .bottom-accent {{
    position: absolute;
    bottom: 80px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 28px;
    color: {spec['accent']['color']};
    opacity: 0.6;
    letter-spacing: 8px;
  }}
</style>
</head>
<body>
  <div class="cover">
    <div class="accent-bar"></div>
    <div class="title">{title['text']}</div>
    <div class="subtitle">{subtitle['text']}</div>
    <div class="bottom-accent">XIAOHONGSHU</div>
  </div>
</body>
</html>"""

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(html)

        return html

    def get_style_list(self) -> List[Dict]:
        """获取所有封面风格列表"""
        return [
            {"key": k, "name": v["name"], "description": v["description"]}
            for k, v in COVER_STYLES.items()
        ]
