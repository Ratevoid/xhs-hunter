# 🎯 xhs-hunter

> 一站式小红书变现工具：对标账号分析 → 选题提取 → 文案生成 → 封面制作 → 数据监控

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-orange.svg)]()

## ✨ 功能特性

### 🔍 对标账号分析
- 内置12个高粉丝高净值账号库，覆盖8大赛道
- 深度分析账号内容模式、爆款规律、选题方向
- 提取爆款标题关键词、发布时间规律、互动率
- 多账号对比分析，找出共同爆款密码

### 💡 智能选题生成
- 8大爆款选题公式（痛点解决、清单汇总、数字量化、提问好奇、情绪共鸣、反常识、对比变化、教程步骤）
- 基于对标账号分析生成精准选题
- 8大赛道关键词库，自动填充模板变量
- 潜力评分系统，优先做高潜力选题

### ✍️ 文案自动生成
- 小红书风格文案，开头+正文+结尾完整结构
- 自动生成5个标题变体用于A/B测试
- 8大赛道专属正文要点内容库
- 自动生成5-8个精准标签

### 🎨 封面设计生成
- 5种封面风格（极简风、杂志风、可爱风、专业风、生活风）
- 自动生成AI绘图提示词
- 输出HTML格式封面，可直接截图使用
- 完整设计规范（配色、字号、排版）

### 📊 数据追踪监控
- 记录每篇内容的浏览、点赞、评论、收藏、分享、涨粉、收入
- 日报/周报/月报自动生成
- 爆款自动识别（收藏率>5%或浏览>1万）
- 趋势分析，找出最佳内容类型

### 💰 变现策略顾问
- 5个成长阶段的变现策略（0-500粉 → 1万粉+）
- 8大赛道专属变现建议（广告品类、客单价、转化技巧）
- 商单报价指南（按粉丝数定价）
- 每周检查清单，确保不遗漏

## 🚀 快速开始

### 安装

```bash
# 克隆项目
git clone https://github.com/yourname/xhs-hunter.git
cd xhs-hunter

# 安装依赖
pip install -r requirements.txt

# 安装为命令行工具
pip install -e .
```

### 初始化项目

```bash
# 创建项目（选择赛道）
xhs init --name "我的小红书项目" --category "职场搞钱"
```

### 完整工作流

```bash
# 1. 导入内置热门账号库
xhs account import

# 2. 查看账号列表
xhs account list

# 3. 深度分析对标账号
xhs analyze 1 --output analysis.json

# 4. 基于对标账号生成选题
xhs topic generate --account-id 1 --count 10

# 5. 一键生成完整内容（选题+文案+封面）
xhs content create --account-id 1 --count 3

# 6. 查看生成的内容
xhs content list

# 7. 发布后记录数据
xhs data record --content-id 1 --views 5000 --likes 200 --collects 150

# 8. 查看数据报告
xhs data report --type daily

# 9. 查看变现策略
xhs strategy --followers 800 --category "职场搞钱"
```

## 📁 项目结构

```
xhs-hunter/
├── xhs_hunter/              # 核心代码
│   ├── __init__.py
│   ├── cli.py               # CLI入口
│   ├── config.py            # 配置管理
│   ├── database.py          # SQLite数据库
│   ├── models.py            # 数据模型
│   ├── utils.py             # 工具函数
│   ├── account_analyzer.py  # 账号分析器
│   ├── topic_generator.py   # 选题生成器
│   ├── copy_generator.py    # 文案生成器
│   ├── cover_generator.py   # 封面生成器
│   ├── content_creator.py   # 内容创建器
│   ├── data_tracker.py      # 数据追踪器
│   └── strategy_advisor.py  # 策略顾问
├── data/
│   └── hot_accounts.json    # 内置热门账号库
├── templates/                # 模板文件
├── tests/                    # 测试
├── requirements.txt
├── pyproject.toml
├── LICENSE
└── README.md
```

## 🎯 8大爆款选题公式

| 公式类型 | 模板示例 | 适用场景 |
|---------|---------|---------|
| 痛点解决型 | 别再XX了！XX才是正确做法 | 搜索流量稳定 |
| 清单汇总型 | 10个XX推荐，第3个绝了 | 收藏率极高 |
| 数字量化型 | 7天XX，变化太明显了 | 结果导向 |
| 提问好奇型 | 为什么XX？90%的人都错了 | 互动率高 |
| 情绪共鸣型 | 谁懂啊！这个XX治好我的XX | 评论多 |
| 反常识型 | 别再XX了！越XX越XX | 讨论度高 |
| 对比变化型 | XX前vsXX后｜500块大变样 | 直观有说服力 |
| 教程步骤型 | 手把手教你XX｜3分钟出结果 | 长尾流量好 |

## 💰 变现路径

```
0-500粉    → 置换合作 + 虚拟资料销售 + 好物体验
500-1000粉 → 小品牌商单 + 带货佣金 + 通告平台接单
1k-5k粉    → 蒲公英商单(200-800/篇) + 知识付费 + 私域
5k-1w粉    → 中高端商单(500-2000/篇) + 课程 + 开薯店
1w+粉      → 高端商单(2000+/篇) + 自有品牌 + 线下活动
```

## 📊 数据指标说明

小红书2026年算法核心指标（CES评分）：

```
CES = 点赞×1 + 收藏×1 + 评论×4 + 转发×4 + 关注×8
```

- **搜索流量占比65%**：标题前5字必须埋关键词
- **收藏率是核心**：目标 >5%，清单型和教程型天然高
- **长评论权重高**：超过15字的评论权重更高
- **流量平权**：50%流量分配给千粉以下用户

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## ⚠️ 免责声明

本工具仅供学习和研究使用。使用时请遵守小红书平台规则，不要用于违规操作。收入数据为行业普遍区间，实际收入因个人执行力而异。

---

**祝你早日变现成功！🚀**
