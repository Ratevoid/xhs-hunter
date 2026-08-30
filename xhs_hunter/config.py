"""配置管理"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any


DEFAULT_CONFIG = {
    "project": {
        "name": "my-xhs-project",
        "category": "职场搞钱",
        "target_audience": "25-35岁上班族",
    },
    "account": {
        "username": "",
        "nickname": "",
        "bio": "",
    },
    "monetization": {
        "primary": "商单+带货",
        "secondary": "知识付费",
        "target_monthly_income": 5000,
    },
    "content": {
        "posts_per_week": 3,
        "best_post_times": ["12:00", "18:00", "21:00"],
        "note_type": "image",  # image / video
        "image_count": 6,
    },
    "ai": {
        "enabled": False,
        "provider": "openai",
        "api_key": "",
        "model": "gpt-4o",
        "base_url": "",
    },
    "image_generation": {
        "enabled": False,
        "provider": "dalle",
        "api_key": "",
        "size": "1024x1536",  # 小红书竖版比例
    },
    "data_tracking": {
        "enabled": True,
        "check_interval_hours": 24,
        "auto_export": True,
    },
}


class ConfigManager:
    """配置管理器"""

    def __init__(self, project_dir: str = None):
        self.project_dir = Path(project_dir) if project_dir else Path.cwd()
        self.config_path = self.project_dir / "xhs-config.yaml"
        self._config = None

    def load(self) -> Dict[str, Any]:
        """加载配置"""
        if self.config_path.exists():
            with open(self.config_path, "r", encoding="utf-8") as f:
                self._config = yaml.safe_load(f)
        else:
            self._config = DEFAULT_CONFIG.copy()
        return self._config

    def save(self, config: Dict[str, Any] = None):
        """保存配置"""
        if config:
            self._config = config
        if not self._config:
            self._config = DEFAULT_CONFIG.copy()
        self.project_dir.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            yaml.dump(self._config, f, allow_unicode=True, default_flow_style=False)

    def get(self, key: str, default=None):
        """获取配置项，支持点分隔路径"""
        if not self._config:
            self.load()
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value):
        """设置配置项"""
        if not self._config:
            self.load()
        keys = key.split(".")
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save()

    def init_project(self, name: str = "my-xhs-project", category: str = "职场搞钱"):
        """初始化项目"""
        config = DEFAULT_CONFIG.copy()
        config["project"]["name"] = name
        config["project"]["category"] = category
        self._config = config
        self.save()
        # 创建必要目录
        (self.project_dir / "covers").mkdir(exist_ok=True)
        (self.project_dir / "drafts").mkdir(exist_ok=True)
        (self.project_dir / "exports").mkdir(exist_ok=True)
        return self._config
