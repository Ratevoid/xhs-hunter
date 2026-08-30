"""数据模型定义"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Dict, Optional
import json


@dataclass
class Account:
    """对标账号模型"""
    id: Optional[int] = None
    username: str = ""
    nickname: str = ""
    followers: int = 0
    following: int = 0
    likes: int = 0
    notes_count: int = 0
    category: str = ""  # 赛道分类
    bio: str = ""
    avatar_url: str = ""
    homepage_url: str = ""
    monetization_type: str = ""  # 主要变现方式
    avg_likes: float = 0.0  # 平均点赞
    avg_comments: float = 0.0  # 平均评论
    avg_collects: float = 0.0  # 平均收藏
    engagement_rate: float = 0.0  # 互动率
    notes: List[Dict] = field(default_factory=list)  # 笔记列表
    tags: List[str] = field(default_factory=list)  # 标签
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict):
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class Note:
    """笔记模型"""
    id: Optional[int] = None
    account_id: Optional[int] = None
    title: str = ""
    content: str = ""
    note_type: str = "image"  # image / video
    likes: int = 0
    comments: int = 0
    collects: int = 0
    shares: int = 0
    topic_tags: List[str] = field(default_factory=list)
    publish_time: str = ""
    note_url: str = ""
    cover_url: str = ""
    is_hot: bool = False  # 是否爆款
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return asdict(self)


@dataclass
class Topic:
    """选题模型"""
    id: Optional[int] = None
    title: str = ""
    category: str = ""
    formula_type: str = ""  # 选题公式类型
    keywords: List[str] = field(default_factory=list)
    target_audience: str = ""
    pain_point: str = ""
    solution: str = ""
    reference_notes: List[int] = field(default_factory=list)  # 参考笔记ID
    potential_score: float = 0.0  # 潜力评分
    status: str = "pending"  # pending / approved / published / abandoned
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return asdict(self)


@dataclass
class Content:
    """完整内容模型（选题+文案+封面）"""
    id: Optional[int] = None
    topic_id: Optional[int] = None
    title: str = ""
    body: str = ""  # 正文文案
    tags: List[str] = field(default_factory=list)
    cover_prompt: str = ""  # 封面生成提示词
    cover_path: str = ""  # 封面图本地路径
    images: List[str] = field(default_factory=list)  # 配图路径列表
    status: str = "draft"  # draft / ready / published
    publish_time: str = ""
    platform_data: Dict = field(default_factory=dict)  # 发布后数据
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return asdict(self)


@dataclass
class DataRecord:
    """数据记录模型"""
    id: Optional[int] = None
    content_id: Optional[int] = None
    date: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d"))
    views: int = 0
    likes: int = 0
    comments: int = 0
    collects: int = 0
    shares: int = 0
    followers_gained: int = 0
    revenue: float = 0.0  # 当日收入
    notes: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return asdict(self)
