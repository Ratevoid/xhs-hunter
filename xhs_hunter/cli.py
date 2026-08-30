"""xhs-hunter CLI 入口"""
import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from .config import ConfigManager
from .database import Database
from .models import Account, Note, Topic
from .account_analyzer import AccountAnalyzer
from .topic_generator import TopicGenerator
from .copy_generator import CopyGenerator
from .cover_generator import CoverGenerator
from .content_creator import ContentCreator
from .data_tracker import DataTracker
from .strategy_advisor import StrategyAdvisor
from .utils import format_number

console = Console()


def get_db():
    """获取数据库实例"""
    return Database("xhs-hunter.db")


def get_config():
    """获取配置管理器"""
    return ConfigManager(".")


# ============ 主命令组 ============

@click.group()
@click.version_option(version="1.0.0", prog_name="xhs-hunter")
def cli():
    """xhs-hunter: 一站式小红书变现工具

    对标账号分析 → 选题提取 → 文案生成 → 封面制作 → 数据监控
    """
    pass


# ============ init 命令 ============

@cli.command()
@click.option("--name", "-n", default="my-xhs-project", help="项目名称")
@click.option("--category", "-c", default="职场搞钱",
              type=click.Choice(["职场搞钱", "美妆护肤", "穿搭", "母婴育儿",
                                  "家居好物", "美食", "AI工具", "个人成长"]),
              help="赛道分类")
def init(name, category):
    """初始化项目"""
    config = get_config()
    config.init_project(name=name, category=category)
    db = get_db()
    db.close()

    console.print(Panel.fit(
        f"[bold green]项目初始化成功！[/bold green]\n\n"
        f"项目名称: {name}\n"
        f"赛道分类: {category}\n\n"
        f"接下来你可以：\n"
        f"  1. xhs account import  导入内置热门账号\n"
        f"  2. xhs analyze <id>    分析对标账号\n"
        f"  3. xhs content create   一键生成内容\n"
        f"  4. xhs strategy         查看变现策略",
        title="xhs-hunter",
        border_style="green"
    ))


# ============ account 命令组 ============

@cli.group()
def account():
    """对标账号管理"""
    pass


@account.command("list")
@click.option("--category", "-c", default=None, help="按赛道筛选")
@click.option("--min-followers", "-m", default=0, type=int, help="最低粉丝数")
@click.option("--limit", "-l", default=20, type=int, help="显示数量")
def account_list(category, min_followers, limit):
    """列出对标账号"""
    db = get_db()
    accounts = db.list_accounts(category=category, min_followers=min_followers, limit=limit)
    db.close()

    if not accounts:
        console.print("[yellow]暂无账号数据，先运行 xhs account import 导入内置账号[/yellow]")
        return

    table = Table(title="对标账号列表", show_lines=True)
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("昵称", style="bold")
    table.add_column("赛道", style="magenta")
    table.add_column("粉丝", justify="right", style="green")
    table.add_column("获赞", justify="right")
    table.add_column("笔记数", justify="right")
    table.add_column("互动率", justify="right", style="yellow")

    for a in accounts:
        table.add_row(
            str(a["id"]),
            a["nickname"][:15],
            a["category"] or "-",
            format_number(a["followers"]),
            format_number(a["likes"]),
            str(a["notes_count"]),
            f"{a['engagement_rate']}%" if a["engagement_rate"] else "-",
        )

    console.print(table)


@account.command("import")
@click.option("--category", "-c", default=None, help="只导入指定赛道")
def account_import(category):
    """导入内置热门账号库"""
    db = get_db()

    # 加载内置账号数据
    data_file = Path(__file__).parent.parent / "data" / "hot_accounts.json"
    if not data_file.exists():
        console.print("[red]内置账号数据文件不存在[/red]")
        db.close()
        return

    with open(data_file, "r", encoding="utf-8") as f:
        accounts_data = json.load(f)

    imported = 0
    skipped = 0
    for acc_data in accounts_data:
        if category and acc_data.get("category") != category:
            continue
        account = Account(
            username=acc_data.get("username", ""),
            nickname=acc_data.get("nickname", ""),
            followers=acc_data.get("followers", 0),
            following=acc_data.get("following", 0),
            likes=acc_data.get("likes", 0),
            notes_count=acc_data.get("notes_count", 0),
            category=acc_data.get("category", ""),
            bio=acc_data.get("bio", ""),
            homepage_url=acc_data.get("homepage_url", ""),
            monetization_type=acc_data.get("monetization_type", ""),
            avg_likes=acc_data.get("avg_likes", 0),
            avg_comments=acc_data.get("avg_comments", 0),
            engagement_rate=acc_data.get("engagement_rate", 0),
            tags=acc_data.get("tags", []),
        )
        try:
            db.add_account(account)
            imported += 1
        except Exception:
            skipped += 1

    db.close()
    console.print(f"[green]成功导入 {imported} 个账号[/green]" +
                  (f"，跳过 {skipped} 个已存在账号" if skipped else ""))


@account.command("add")
@click.option("--username", "-u", required=True, help="账号用户名/ID")
@click.option("--nickname", "-n", required=True, help="账号昵称")
@click.option("--category", "-c", default="其他", help="赛道分类")
@click.option("--followers", "-f", default=0, type=int, help="粉丝数")
def account_add(username, nickname, category, followers):
    """手动添加对标账号"""
    db = get_db()
    account = Account(
        username=username,
        nickname=nickname,
        category=category,
        followers=followers,
    )
    aid = db.add_account(account)
    db.close()
    console.print(f"[green]账号添加成功！ID: {aid}[/green]")


# ============ analyze 命令 ============

@cli.command()
@click.argument("account_id", type=int)
@click.option("--output", "-o", default=None, help="输出分析报告到文件")
def analyze(account_id, output):
    """深度分析对标账号"""
    db = get_db()
    analyzer = AccountAnalyzer(db)
    result = analyzer.analyze_account(account_id)
    db.close()

    if "error" in result:
        console.print(f"[red]{result['error']}[/red]")
        return

    acc = result["account"]
    stats = result["basic_stats"]
    hot = result["hot_analysis"]

    console.print(Panel.fit(
        f"[bold]{acc['nickname']}[/bold] ｜ {acc.get('category', '-')}\n"
        f"粉丝: {format_number(acc['followers'])} ｜ 获赞: {format_number(acc['likes'])} ｜ "
        f"笔记: {acc['notes_count']}\n"
        f"平均点赞: {stats.get('avg_likes', 0)} ｜ 爆款率: {stats.get('hot_rate', 0)}% ｜ "
        f"最高点赞: {format_number(stats.get('max_likes', 0))}",
        title="账号概览",
        border_style="cyan"
    ))

    # 爆款标题关键词
    if hot.get("top_title_keywords"):
        console.print("\n[bold yellow]🔥 爆款标题高频词:[/bold yellow]")
        kws = "  ".join([f"{kw}({cnt})" for kw, cnt in hot["top_title_keywords"][:10]])
        console.print(kws)

    # 选题模式
    if result.get("topic_patterns"):
        console.print("\n[bold magenta]📊 高互动选题模式:[/bold magenta]")
        for i, p in enumerate(result["topic_patterns"][:5], 1):
            console.print(f"  {i}. [cyan]{p['keyword']}[/cyan] "
                          f"(平均点赞 {p['avg_likes']}, {p['note_count']}篇)")

    # 建议
    console.print("\n[bold green]💡 模仿建议:[/bold green]")
    for rec in result.get("recommendations", []):
        console.print(f"  • {rec}")

    # 输出到文件
    if output:
        with open(output, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        console.print(f"\n[green]完整分析报告已保存到: {output}[/green]")


# ============ topic 命令组 ============

@cli.group()
def topic():
    """选题管理"""
    pass


@topic.command("generate")
@click.option("--category", "-c", default="职场搞钱", help="赛道分类")
@click.option("--account-id", "-a", default=None, type=int, help="基于对标账号生成")
@click.option("--count", "-n", default=10, type=int, help="生成数量")
def topic_generate(category, account_id, count):
    """生成选题"""
    db = get_db()
    gen = TopicGenerator(db)

    if account_id:
        topics = gen.generate_from_account(account_id, count=count, category=category)
    else:
        topics = gen.generate_by_category(category, count=count)

    db.close()

    table = Table(title=f"生成的选题（{category}）", show_lines=True)
    table.add_column("ID", style="cyan")
    table.add_column("潜力分", justify="right", style="yellow")
    table.add_column("公式类型", style="magenta")
    table.add_column("选题标题", style="bold")

    for t in topics:
        table.add_row(str(t.id), f"{t.potential_score}", t.formula_type, t.title[:40])

    console.print(table)
    console.print(f"\n[green]共生成 {len(topics)} 个选题，已保存到数据库[/green]")


@topic.command("list")
@click.option("--status", "-s", default=None, help="按状态筛选")
@click.option("--limit", "-l", default=20, type=int, help="显示数量")
def topic_list(status, limit):
    """列出选题"""
    db = get_db()
    topics = db.list_topics(status=status, limit=limit)
    db.close()

    if not topics:
        console.print("[yellow]暂无选题，运行 xhs topic generate 生成[/yellow]")
        return

    table = Table(title="选题库")
    table.add_column("ID", style="cyan")
    table.add_column("潜力分", justify="right", style="yellow")
    table.add_column("状态", style="magenta")
    table.add_column("标题")

    for t in topics:
        table.add_row(str(t["id"]), f"{t['potential_score']}", t["status"], t["title"][:45])

    console.print(table)


@topic.command("formulas")
def topic_formulas():
    """查看所有选题公式"""
    gen = TopicGenerator(get_db())
    formulas = gen.get_formula_list()
    get_db().close()

    for f in formulas:
        console.print(f"\n[bold cyan]{f['name']}[/bold cyan] - {f['description']}")
        for t in f["templates"][:2]:
            console.print(f"  例: {t}")


# ============ content 命令组 ============

@cli.group()
def content():
    """内容创作"""
    pass


@content.command("create")
@click.option("--topic-id", "-t", default=None, type=int, help="基于指定选题创建")
@click.option("--category", "-c", default="职场搞钱", help="赛道分类")
@click.option("--account-id", "-a", default=None, type=int, help="基于对标账号创建")
@click.option("--count", "-n", default=1, type=int, help="创建数量")
@click.option("--cover-style", "-s", default=None, help="封面风格")
def content_create(topic_id, category, account_id, count, cover_style):
    """一键生成完整内容（选题+文案+封面）"""
    db = get_db()
    creator = ContentCreator(db)

    if topic_id:
        topic_data = db.list_topics(limit=100)
        topic = next((t for t in topic_data if t["id"] == topic_id), None)
        if not topic:
            console.print(f"[red]选题ID {topic_id} 不存在[/red]")
            db.close()
            return
        from .models import Topic as TopicModel
        t = TopicModel(**{k: v for k, v in topic.items()
                         if k in TopicModel.__dataclass_fields__})
        t.id = topic["id"]
        result = creator.create_from_topic(t, cover_style=cover_style)
        results = [result]
    else:
        results = creator.create_batch(category, count=count, account_id=account_id,
                                        cover_style=cover_style)

    db.close()

    for i, r in enumerate(results):
        if "error" in r:
            console.print(f"[red]内容{i+1}生成失败: {r['error']}[/red]")
            continue

        console.print(Panel.fit(
            f"[bold green]内容生成成功！[/bold green]\n\n"
            f"内容ID: {r['content_id']}\n"
            f"标题: {r['topic']['title'][:50]}\n"
            f"赛道: {r['topic']['category']} ｜ 公式: {r['topic']['formula_type']}\n"
            f"潜力评分: {r['topic']['potential_score']}\n\n"
            f"封面风格: {r['cover']['style']}\n"
            f"文案字数: {r['copy']['word_count']}\n\n"
            f"[bold]生成文件:[/bold]\n"
            f"  草稿: {r['files']['markdown']}\n"
            f"  封面: {r['files']['cover_html']}",
            title=f"内容 #{i+1}",
            border_style="green"
        ))

        # 显示标题变体
        console.print("\n[bold yellow]📌 标题变体（A/B测试）:[/bold yellow]")
        for j, v in enumerate(r["title_variants"], 1):
            console.print(f"  {j}. {v}")


@content.command("list")
@click.option("--status", "-s", default=None, help="按状态筛选")
@click.option("--limit", "-l", default=20, type=int, help="显示数量")
def content_list(status, limit):
    """列出内容草稿"""
    db = get_db()
    contents = db.list_contents(status=status, limit=limit)
    db.close()

    if not contents:
        console.print("[yellow]暂无内容，运行 xhs content create 生成[/yellow]")
        return

    table = Table(title="内容列表")
    table.add_column("ID", style="cyan")
    table.add_column("状态", style="magenta")
    table.add_column("标题")
    table.add_column("创建时间")

    for c in contents:
        table.add_row(str(c["id"]), c["status"], c["title"][:40],
                      c["created_at"][:10])

    console.print(table)


# ============ data 命令组 ============

@cli.group()
def data():
    """数据追踪"""
    pass


@data.command("record")
@click.option("--content-id", "-c", required=True, type=int, help="内容ID")
@click.option("--views", "-v", default=0, type=int, help="浏览量")
@click.option("--likes", "-l", default=0, type=int, help="点赞数")
@click.option("--comments", default=0, type=int, help="评论数")
@click.option("--collects", default=0, type=int, help="收藏数")
@click.option("--shares", default=0, type=int, help="分享数")
@click.option("--followers", "-f", default=0, type=int, help="涨粉数")
@click.option("--revenue", "-r", default=0.0, type=float, help="收入")
@click.option("--date", "-d", default=None, help="日期 (YYYY-MM-DD)")
def data_record(content_id, views, likes, comments, collects, shares,
                followers, revenue, date):
    """记录内容数据"""
    db = get_db()
    tracker = DataTracker(db)
    rid = tracker.record(
        content_id=content_id, views=views, likes=likes, comments=comments,
        collects=collects, shares=shares, followers_gained=followers,
        revenue=revenue, date=date
    )
    db.close()
    console.print(f"[green]数据记录成功！ID: {rid}[/green]")


@data.command("report")
@click.option("--type", "-t", default="daily",
              type=click.Choice(["daily", "weekly", "monthly"]),
              help="报告类型")
@click.option("--output", "-o", default=None, help="输出到文件")
def data_report(type, output):
    """生成数据报告"""
    db = get_db()
    tracker = DataTracker(db)

    if type == "daily":
        report = tracker.get_daily_report()
    elif type == "weekly":
        report = tracker.get_weekly_report()
    else:
        report = tracker.get_monthly_report()

    db.close()

    if "error" in report:
        console.print(f"[yellow]{report['error']}[/yellow]")
        return

    console.print(Panel.fit(
        f"[bold]{type.upper()}报告[/bold]\n\n"
        f"总浏览: {format_number(report.get('total_views', 0))}\n"
        f"总点赞: {format_number(report.get('total_likes', 0))}\n"
        f"总收藏: {format_number(report.get('total_collects', 0))}\n"
        f"涨粉: {report.get('total_followers_gained', 0)}\n"
        f"收入: ¥{report.get('total_revenue', 0)}",
        title="数据报告",
        border_style="blue"
    ))

    if output:
        with open(output, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        console.print(f"[green]报告已保存到: {output}[/green]")


# ============ strategy 命令 ============

@cli.command()
@click.option("--followers", "-f", default=0, type=int, help="当前粉丝数")
@click.option("--category", "-c", default="职场搞钱", help="赛道分类")
def strategy(followers, category):
    """查看变现策略"""
    db = get_db()
    advisor = StrategyAdvisor(db)
    result = advisor.get_full_strategy(followers, category)
    pricing = advisor.get_pricing_guide(followers)
    db.close()

    console.print(Panel.fit(
        f"[bold]当前阶段:[/bold] {result['current_stage']}\n"
        f"[bold]月收入目标:[/bold] {result['monthly_income_target']}\n"
        f"[bold]阶段重点:[/bold] {result['stage_focus']}\n"
        f"[bold]商单报价:[/bold] {pricing['price_range']}",
        title="变现策略概览",
        border_style="yellow"
    ))

    console.print("\n[bold magenta]💰 变现方式:[/bold magenta]")
    for s in result["stage_strategies"]:
        console.print(f"  • [cyan]{s['name']}[/cyan]（难度:{s['difficulty']}）- {s['desc']}")

    console.print(f"\n[bold green]🎯 赛道({category})变现特点:[/bold green]")
    console.print(f"  主要变现: {result['category_primary']}")
    console.print(f"  广告品类: {', '.join(result['category_ad_categories'])}")
    console.print(f"  广告单价: {result['category_avg_cpm']}")
    for tip in result["category_tips"]:
        console.print(f"  💡 {tip}")

    console.print("\n[bold blue]📋 行动计划:[/bold blue]")
    for phase in result["action_plan"]:
        console.print(f"\n  [bold]{phase['phase']}:[/bold]")
        for action in phase["actions"]:
            console.print(f"    ✓ {action}")


# ============ cover 命令组 ============

@cli.group()
def cover():
    """封面设计"""
    pass


@cover.command("styles")
def cover_styles():
    """查看封面风格列表"""
    gen = CoverGenerator()
    styles = gen.get_style_list()
    for s in styles:
        console.print(f"  [cyan]{s['key']}[/cyan] - {s['name']}: {s['description']}")


@cover.command("generate")
@click.option("--title", "-t", required=True, help="封面标题")
@click.option("--category", "-c", default="职场搞钱", help="赛道分类")
@click.option("--style", "-s", default=None, help="封面风格")
@click.option("--output", "-o", default="cover.html", help="输出HTML文件")
def cover_generate(title, category, style, output):
    """生成封面HTML"""
    from .models import Topic as TopicModel
    gen = CoverGenerator()
    topic = TopicModel(title=title, category=category)
    cover_data = gen.generate_prompt(topic, style=style)
    gen.generate_html_cover(cover_data, output)

    console.print(Panel.fit(
        f"[bold green]封面生成成功！[/bold green]\n\n"
        f"风格: {cover_data['style']}\n"
        f"主标题: {cover_data['main_title']}\n"
        f"副标题: {cover_data['subtitle']}\n"
        f"背景色: {cover_data['bg_color']}\n"
        f"文字色: {cover_data['text_color']}\n\n"
        f"文件: {output}\n\n"
        f"[bold]AI绘图提示词:[/bold]\n{cover_data['ai_prompt'][:200]}...",
        title="封面设计",
        border_style="magenta"
    ))


if __name__ == "__main__":
    cli()
